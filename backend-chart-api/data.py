"""
data.py - Download price data.

Main function: load_prices(symbol, timeframe)
Returns a DataFrame with columns Open, High, Low, Close, Volume and an extra
column "closed" that is True when the candle has finished.

Where the candles come from (see assets.py):
    XAUUSD  Yahoo gold futures moved by the futures/spot gap ("basis"), and the
            real-time spot candles recorded by live_feed.py on top of them.
    BTCUSD  Binance public API (real time, free, no key).
    others  Yahoo Finance (about 10 minutes late for futures).
"""
import logging
import time

import pandas as pd
import requests
import yfinance as yf

from assets import Asset, get_asset
from config import DATA_DELAY, TIMEFRAMES
from live_store import get_store

log = logging.getLogger("data")

# Real-time sources: a candle counts as closed a few seconds after its end time.
LIVE_DELAY = pd.Timedelta(seconds=3)


class DataError(Exception):
    """Raised when price data cannot be downloaded or is empty."""


def _flatten_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Newer yfinance versions return MultiIndex columns like ("Close", "GC=F").
    We only download one symbol, so keep just the first level ("Close").
    """
    if isinstance(df.columns, pd.MultiIndex):
        df = df.copy()
        # Find which level holds the price names (Open/High/...)
        for level in range(df.columns.nlevels):
            if "Close" in df.columns.get_level_values(level):
                df.columns = df.columns.get_level_values(level)
                break
    return df


EXCHANGE_TZ = "America/New_York"   # gold futures (COMEX) trade on New York time


def _last_daily_candle_closed(last_start: pd.Timestamp, weekly: bool, now_ny: pd.Timestamp) -> bool:
    """
    Daily/weekly gold candles: the trading day ends at 17:00 New York time and the
    next one starts at 18:00 (on Friday the market stays shut until Sunday 18:00).

    Yahoo labels the candle that is forming right now with today's date. On a Sunday
    evening that is even a "Sunday" candle. So we only call the newest candle
    closed while the market is shut after that candle's session.
    """
    day = last_start.normalize()
    if day.weekday() >= 5:                      # Sat/Sun label = session still forming
        return False
    session_end = day + pd.Timedelta(hours=17)
    if weekly:                                  # weekly candle ends Friday 17:00
        session_end += pd.Timedelta(days=4)
    if session_end.weekday() == 4:              # Friday -> reopens Sunday 18:00
        next_open = session_end + pd.Timedelta(days=2, hours=1)
    else:                                       # weekday -> reopens 1 hour later
        next_open = session_end + pd.Timedelta(hours=1)
    return session_end <= now_ny < next_open


def mark_closed_candles(df: pd.DataFrame, timeframe: str, now=None,
                        delay=DATA_DELAY, always_open: bool = False) -> pd.DataFrame:
    """
    Add a "closed" column (True = the candle has finished).

    Intraday candles: all older candles are closed; the newest one is closed
    when its end time + the data delay (Yahoo is ~10 min late) is in the past.
    Daily/weekly candles: all older candles are closed; the newest one is
    checked against the market hours (see above). Markets open 24/7 (BTC) have
    no session: their newest candle is closed once its end time has passed.
    """
    df = df.copy()
    candle_length = TIMEFRAMES[timeframe]["candle"]

    index = df.index
    if index.tz is None:          # daily data from Yahoo has no time zone
        index = index.tz_localize(EXCHANGE_TZ)
    if now is None:
        now = pd.Timestamp.now(tz="UTC")
    now = pd.Timestamp(now)
    if now.tzinfo is None:
        now = now.tz_localize("UTC")

    if always_open:
        closed = [True] * len(df)
        closed[-1] = bool(index[-1] + candle_length + delay <= now)
        df["closed"] = closed
    elif candle_length >= pd.Timedelta(days=1):
        closed = [True] * len(df)
        closed[-1] = _last_daily_candle_closed(
            index[-1].tz_convert(EXCHANGE_TZ),
            weekly=candle_length >= pd.Timedelta(days=7),
            now_ny=now.tz_convert(EXCHANGE_TZ),
        )
        df["closed"] = closed
    else:
        # Every candle except the newest is finished (newer data exists after it).
        # The newest one only counts as closed once Yahoo has delivered its full
        # data: its end time + the data delay must be in the past.
        closed = [True] * len(df)
        closed[-1] = bool(index[-1] + candle_length + delay <= now)
        df["closed"] = closed
    return df


def resample_candles(df: pd.DataFrame, rule: str) -> pd.DataFrame:
    """
    Join small candles into bigger ones (for example 1h -> 4h).
    Each new candle starts at the left edge of its time bucket.
    """
    agg = {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}
    out = df.resample(rule, label="left", closed="left").agg(agg)
    return out.dropna(subset=["Close"])   # drop buckets with no trading (weekends etc.)


def load_live_bar(symbol: str, basis: float | None = None) -> pd.Series:
    """
    Return the newest 1-minute candle (Open/High/Low/Close, time = its index).
    Used by the website to move the last candle every few seconds.
    Note: Yahoo's gold futures data is delayed about 10 minutes.
    For XAUUSD / BTCUSD this is only the fallback when the live feed is down.
    """
    asset = get_asset(symbol)
    if asset is not None:
        symbol = asset.yahoo
    try:
        df = yf.download(symbol, period="2d", interval="1m", auto_adjust=False,
                         progress=False, threads=False)
    except Exception as exc:
        raise DataError(f"Live price download failed: {exc}") from exc
    if df is None or df.empty:
        raise DataError(f"No live price for '{symbol}'")
    df = _flatten_columns(df).dropna(subset=["Close"])
    if df.empty:
        raise DataError(f"No live price for '{symbol}'")
    if basis:
        df = _shift(df, basis)
    return df.iloc[-1]


def _yahoo_prices(symbol: str, timeframe: str) -> pd.DataFrame:
    """Download OHLCV candles from Yahoo Finance (no "closed" column yet)."""
    if timeframe not in TIMEFRAMES:
        raise DataError(f"Unknown timeframe '{timeframe}'. Use one of: {list(TIMEFRAMES)}")

    tf = TIMEFRAMES[timeframe]
    period = tf["period"]
    try:
        df = yf.download(
            symbol,
            period=period,
            interval=tf["interval"],
            auto_adjust=False,
            progress=False,
            threads=False,
        )
    except Exception as exc:  # network problems etc.
        raise DataError(f"Download failed for {symbol} ({timeframe}): {exc}") from exc

    if df is None or df.empty:
        raise DataError(
            f"No data returned for '{symbol}' ({timeframe}, {period}). "
            "Check the symbol name and your internet connection, then try again."
        )

    df = _flatten_columns(df)
    needed = ["Open", "High", "Low", "Close"]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise DataError(f"Downloaded data is missing columns {missing}: got {list(df.columns)}")

    if "Volume" not in df.columns:
        df["Volume"] = 0

    df = df[["Open", "High", "Low", "Close", "Volume"]].astype(float)
    df = df.dropna(subset=needed)                    # remove empty rows
    df = df[~df.index.duplicated(keep="last")]       # remove duplicate times
    df = df.sort_index()

    if "resample" in tf:                              # build bigger candles
        df = resample_candles(df, tf["resample"])

    if df.empty:
        raise DataError(f"All rows for '{symbol}' ({timeframe}) were empty.")

    return df


def load_prices(symbol: str, timeframe: str, basis: float | None = None) -> pd.DataFrame:
    """
    Download OHLCV data for one symbol and timeframe.
    basis: futures-minus-spot gap for XAUUSD (worked out here when not given).
    """
    if timeframe not in TIMEFRAMES:
        raise DataError(f"Unknown timeframe '{timeframe}'. Use one of: {list(TIMEFRAMES)}")
    asset = get_asset(symbol)
    if asset is None:
        return mark_closed_candles(_yahoo_prices(symbol, timeframe), timeframe)
    if asset.binance:
        try:
            df = load_binance(asset.binance, timeframe).tz_convert(asset.tz)
            df.attrs["btc_source"] = "binance"
            df.attrs["received"] = pd.Timestamp.now(tz="UTC").timestamp()
            return mark_closed_candles(df, timeframe, delay=LIVE_DELAY, always_open=True)
        except DataError as exc:
            log.warning("Binance failed for %s (%s), using Yahoo %s: %s",
                        symbol, timeframe, asset.yahoo, exc)
            df = _yahoo_prices(asset.yahoo, timeframe)
            df.attrs["btc_source"] = "yahoo"
            df.attrs["received"] = pd.Timestamp.now(tz="UTC").timestamp()
            return mark_closed_candles(df, timeframe, always_open=asset.always_open)
    df, real_time = _spot_prices(asset, timeframe, basis)
    return mark_closed_candles(df, timeframe, delay=LIVE_DELAY if real_time else DATA_DELAY)


# ---------------------------------------------------------------------------
# Binance (BTC): free public candles, no key
# ---------------------------------------------------------------------------
BINANCE_URLS = [
    "https://api.binance.com/api/v3/klines",
    "https://data-api.binance.vision/api/v3/klines",   # market-data mirror
]
BINANCE_INTERVALS = {"1m", "3m", "5m", "15m", "30m", "1h", "2h", "4h", "1d", "1w"}
BINANCE_BASE = {"2m": ("1m", "2min"), "10m": ("5m", "10min"), "45m": ("15m", "45min")}
BINANCE_CANDLES = 2000      # candles per timeframe (about what Yahoo gives for gold)


def _binance_get(params: dict) -> list:
    last_exc = None
    for url in BINANCE_URLS:
        try:
            res = requests.get(url, params=params, timeout=10)
            res.raise_for_status()
            return res.json()
        except Exception as exc:
            last_exc = exc
    raise DataError(f"Binance download failed: {last_exc}")


def load_binance(pair: str, timeframe: str, candles: int = BINANCE_CANDLES) -> pd.DataFrame:
    """Candles from Binance (UTC index). Timeframes Binance lacks are built from smaller ones."""
    if timeframe in BINANCE_INTERVALS:
        interval, rule, factor = timeframe, None, 1
    else:
        interval, rule = BINANCE_BASE[timeframe]
        factor = int(pd.Timedelta(rule) / pd.Timedelta(interval.replace("m", "min")))
    wanted = min(candles * factor, 4000)
    rows, end = [], None
    while len(rows) < wanted:
        params = {"symbol": pair, "interval": interval, "limit": min(1000, wanted - len(rows))}
        if end is not None:
            params["endTime"] = end
        page = _binance_get(params)
        if not page:
            break
        rows = page + rows
        end = int(page[0][0]) - 1
        if len(page) < params["limit"]:
            break
    if not rows:
        raise DataError(f"No Binance data for '{pair}' ({timeframe})")
    df = pd.DataFrame([r[:6] for r in rows], columns=["t", "Open", "High", "Low", "Close", "Volume"])
    df.index = pd.to_datetime(df.pop("t").astype("int64"), unit="ms", utc=True)
    df.index.name = None
    df = df.astype(float)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    if rule:
        df = resample_candles(df, rule)
    return df


# ---------------------------------------------------------------------------
# Spot gold (XAUUSD): Yahoo futures history + real-time spot candles
# ---------------------------------------------------------------------------
def _candle_rule(timeframe: str) -> str:
    tf = TIMEFRAMES[timeframe]
    if "resample" in tf:
        return tf["resample"]
    minutes = int(tf["candle"].total_seconds() // 60)
    return f"{minutes}min" if minutes < 60 else f"{minutes // 60}h"


def _shift(df: pd.DataFrame, basis: float) -> pd.DataFrame:
    df = df.copy()
    df[["Open", "High", "Low", "Close"]] -= basis
    return df


def compute_basis(asset: Asset) -> float | None:
    """
    Futures-minus-spot gap in $: the median difference of 1-minute closes over the
    minutes both sources have (Yahoo futures are ~10 min late, so it compares the
    same minutes, not the newest prices). None when there is no spot data.
    """
    store = get_store()
    last = store.last(asset.symbol)
    if last is None:
        return None
    try:
        fut = yf.download(asset.yahoo, period="2d", interval="1m", auto_adjust=False,
                          progress=False, threads=False)
        fut = _flatten_columns(fut).dropna(subset=["Close"])["Close"].astype(float)
    except Exception as exc:
        raise DataError(f"Futures download for the gold basis failed: {exc}") from exc
    if fut.empty:
        return None
    fut.index = fut.index.tz_convert("UTC")
    spot = store.bars(asset.symbol, since=fut.index[0].timestamp())["Close"]
    both = pd.concat([fut, spot], axis=1, join="inner").dropna()
    if len(both) >= 5:
        diff = both.iloc[-120:, 0] - both.iloc[-120:, 1]
        return float(diff.median())
    # No shared minutes yet (feed just started): compare the newest prices if both are recent
    if time.time() - fut.index[-1].timestamp() < 30 * 60 and time.time() - last["tick_ms"] / 1000 < 30 * 60:
        return float(fut.iloc[-1] - last["price"])
    return None


def _spot_prices(asset: Asset, timeframe: str, basis: float | None) -> tuple[pd.DataFrame, bool]:
    """
    Returns (candles, real_time). Candles = futures moved by the basis, with every
    candle the live feed recorded in full replaced by the real spot candle.
    """
    fut = _yahoo_prices(asset.yahoo, timeframe)
    if basis is None:
        try:
            basis = compute_basis(asset)
        except DataError as exc:
            log.warning("%s", exc)
    df = _shift(fut, basis or 0.0)

    store = get_store()
    last = store.last(asset.symbol)
    if last is None:
        return df, False
    candle = TIMEFRAMES[timeframe]["candle"]
    first = fut.index[0]
    since = (first.tz_localize(asset.tz) if first.tzinfo is None else first).timestamp()
    spot = store.bars(asset.symbol, since=since)
    if spot.empty:
        return df, False
    spot.index = spot.index.tz_convert(asset.tz)

    if candle >= pd.Timedelta(days=1):
        # Daily/weekly: keep the futures candles, move the newest one with the spot price.
        idx = df.index[-1]
        start = (idx.tz_localize(asset.tz) if idx.tzinfo is None else idx) - pd.Timedelta(hours=6)
        recent = spot[spot.index >= start]
        if not recent.empty:
            df.iloc[-1, df.columns.get_loc("High")] = max(df["High"].iloc[-1], recent["High"].max())
            df.iloc[-1, df.columns.get_loc("Low")] = min(df["Low"].iloc[-1], recent["Low"].min())
            df.iloc[-1, df.columns.get_loc("Close")] = float(last["price"])
        return df, True

    # Intraday: the live feed records "stretches" of minutes (a gap of more than
    # 10 minutes starts a new one). Inside a stretch the spot candles replace the
    # futures candles; a spot candle counts only if its stretch began before it did.
    gap = spot.index.to_series().diff() > pd.Timedelta(minutes=10)
    gap.iloc[0] = True
    stretch_id = gap.cumsum()
    stretches = [(g.index[0], g.index[-1] + pd.Timedelta(minutes=1))
                 for _, g in spot.groupby(stretch_id)]

    spot_tf = resample_candles(spot, _candle_rule(timeframe))
    keep = pd.Series(False, index=spot_tf.index)
    covered = pd.Series(False, index=df.index)
    for start, end in stretches:
        keep |= (spot_tf.index >= start) & (spot_tf.index < end)
        covered |= (df.index >= start) & (df.index < end)
    full = spot_tf[keep]
    if full.empty:
        return df, False
    df = pd.concat([df[~covered & ~df.index.isin(full.index)], full]).sort_index()
    return df, bool(df.index[-1] == full.index[-1])


def _clean_daily(df: pd.DataFrame) -> pd.DataFrame:
    """Daily candles indexed by plain date (no time zone), so markets line up."""
    df = df.dropna(subset=["Close"]).copy()
    index = df.index
    if index.tz is not None:
        index = index.tz_localize(None)
    df.index = index.normalize()
    return df[~df.index.duplicated(keep="last")].sort_index()


def load_daily(symbol: str, period: str = "10y", basis: float | None = None) -> pd.DataFrame:
    """Long daily history for one symbol (used for statistics and seasonality)."""
    asset = get_asset(symbol)
    if asset is not None:
        symbol = asset.yahoo
    try:
        df = yf.download(symbol, period=period, interval="1d", auto_adjust=False,
                         progress=False, threads=False)
    except Exception as exc:
        raise DataError(f"Daily download failed for {symbol}: {exc}") from exc
    if df is None or df.empty:
        raise DataError(f"No daily data for '{symbol}'")
    df = _flatten_columns(df)
    df = _clean_daily(df[["Open", "High", "Low", "Close"]].astype(float))
    return _shift(df, basis) if basis else df


def load_closes(symbols: list, period: str = "1y") -> pd.DataFrame:
    """
    Daily closing prices for several symbols in ONE download.
    Returns a DataFrame with one column per symbol (missing symbols are left out).
    """
    try:
        df = yf.download(symbols, period=period, interval="1d", auto_adjust=False,
                         progress=False, threads=False, group_by="column")
    except Exception as exc:
        raise DataError(f"Market download failed: {exc}") from exc
    if df is None or df.empty:
        raise DataError("No data for related markets")
    if isinstance(df.columns, pd.MultiIndex):
        level = 0 if "Close" in df.columns.get_level_values(0) else 1
        closes = df.xs("Close", axis=1, level=level)
    else:                                   # only one symbol came back
        closes = df[["Close"]].rename(columns={"Close": symbols[0]})
    closes = closes.astype(float).dropna(axis=1, how="all").dropna(how="all")
    if closes.index.tz is not None:
        closes.index = closes.index.tz_localize(None)
    closes.index = closes.index.normalize()
    return closes[~closes.index.duplicated(keep="last")].sort_index()
