"""
market_service.py - Shared market data fetching, caching, and payload builders.

Used by both app.py (Gunicorn web workers) and worker.py (background cache warmer)
so web requests serve pre-warmed data from SharedCache instead of blocking on Yahoo.
"""
from concurrent.futures import ThreadPoolExecutor
import math
import re
import time

import pandas as pd

import analysis
from market_structure import market_structure
from patterns import chart_structure, scan_patterns
from assets import get_asset, lot_size
from backtest import run_backtest
from confirmation import btc_confirmations, confirmed_entries
from cache import SharedCache, get_cache
import config
from config import DEFAULT_SETTINGS, TIMEFRAMES, Settings
import messages
from data import (
    EXCHANGE_TZ,
    DataError,
    _last_daily_candle_closed,
    compute_basis,
    load_binance,
    load_closes,
    load_daily,
    load_live_bar,
    load_prices,
)
from strategy import (
    BUY,
    NONE,
    SIGNAL_NAMES,
    generate_signals,
    last_closed_candle,
    market_status,
    position_size,
)
from live_store import get_store

ANALYSIS_TIMEFRAMES = ["15m", "1h", "4h", "1d"]
_SYMBOL_RE = re.compile(r"^[A-Z0-9.=^_-]{1,20}$")


def validate_symbol(raw_symbol: str | None) -> str:
    symbol = (raw_symbol or DEFAULT_SETTINGS.symbol).strip().upper()
    if not _SYMBOL_RE.match(symbol):
        raise ValueError(f"Invalid symbol '{symbol}'")
    return symbol


def num(value, digits: int = 2):
    """Round a number; NaN/Inf/None become None (JSON null)."""
    if value is None:
        return None
    value = float(value)
    return None if (math.isnan(value) or math.isinf(value)) else round(value, digits)


def chart_time(ts: pd.Timestamp) -> int:
    """
    The chart library shows times in UTC. We send New York "wall clock" time
    as if it were UTC, so the chart shows exchange time (same as the tables).
    """
    if ts.tzinfo is not None:
        ts = ts.tz_localize(None)
    return int(ts.timestamp())


def text_time(ts: pd.Timestamp, timeframe: str) -> str:
    if TIMEFRAMES[timeframe]["candle"] >= pd.Timedelta(days=1):
        return ts.strftime("%Y-%m-%d")
    return ts.strftime("%Y-%m-%d %H:%M")


def prices_max_age(timeframe: str) -> float:
    """
    How old cached candles may be. Small timeframes refresh more often so a closed
    candle appears soon: 1m -> 20 s, 3m -> 60 s, 1h -> 60 s (never below 15 s).
    """
    candle = TIMEFRAMES[timeframe]["candle"].total_seconds()
    return max(15.0, min(config.CACHE_SECONDS, candle / 3))


BASIS_MAX_AGE = 300          # recompute the gold futures/spot gap every 5 minutes
BASIS_RETRY_SECONDS = 30     # ...or every 30 s while it is still unknown
FEED_ALIVE_SECONDS = 45      # no sign of life from the price source for this long = feed is down


def get_basis(symbol: str, cache: SharedCache | None = None) -> float | None:
    """
    Gap between gold futures (Yahoo) and spot gold (live feed) in $, used to move
    the futures history onto the spot price. None for other symbols or if unknown.
    """
    asset = get_asset(symbol)
    if asset is None or asset.binance:
        return None
    cache = cache or get_cache()
    key = f"basis:{asset.symbol}"
    entry = cache.get_entry(key)
    old = entry[0]["basis"] if entry else None
    if entry is not None and entry[1] <= (BASIS_MAX_AGE if old is not None else BASIS_RETRY_SECONDS):
        return old
    with cache._key_lock(key):
        entry = cache.get_entry(key)
        if entry is not None and entry[1] <= (BASIS_MAX_AGE if entry[0]["basis"] is not None
                                              else BASIS_RETRY_SECONDS):
            return entry[0]["basis"]
        try:
            value = compute_basis(asset)
        except DataError:
            value = None
        value = round(value, 2) if value is not None else old   # keep the last known gap
        cache.set(key, {"basis": value})
        return value


def get_prices(
    symbol: str,
    timeframe: str,
    refresh: bool = False,
    cache: SharedCache | None = None,
    allow_background: bool = True,
) -> pd.DataFrame:
    if timeframe not in TIMEFRAMES:
        raise ValueError(f"Unknown timeframe '{timeframe}'")
    cache = cache or get_cache()
    key = f"prices:{symbol}:{timeframe}"
    return cache.get_or_fetch(
        key,
        max_age=prices_max_age(timeframe),
        fetcher=lambda: load_prices(symbol, timeframe, basis=get_basis(symbol, cache)),
        refresh=refresh,
        stale_max_age=config.STALE_MAX_AGE_SECONDS,
        allow_background=allow_background,
    )


def get_daily(
    symbol: str,
    refresh: bool = False,
    cache: SharedCache | None = None,
    allow_background: bool = True,
) -> pd.DataFrame:
    cache = cache or get_cache()
    return cache.get_or_fetch(
        f"daily10y:{symbol}",
        max_age=config.DAILY_CACHE_SECONDS,
        fetcher=lambda: load_daily(symbol, "10y", basis=get_basis(symbol, cache)),
        refresh=refresh,
        stale_max_age=config.STALE_MAX_AGE_SECONDS,
        allow_background=allow_background,
    )


def get_markets(
    refresh: bool = False,
    cache: SharedCache | None = None,
    allow_background: bool = True,
) -> pd.DataFrame:
    cache = cache or get_cache()
    return cache.get_or_fetch(
        "markets:1y:v2",
        max_age=config.MARKETS_CACHE_SECONDS,
        fetcher=lambda: load_closes(analysis.all_related_symbols(), "1y"),
        refresh=refresh,
        stale_max_age=config.STALE_MAX_AGE_SECONDS,
        allow_background=allow_background,
    )


def _bar_payload(bar_time: pd.Timestamp, o, h, l, c, delay_min: float, source: str) -> dict:
    return {
        "time": chart_time(bar_time),
        "open": num(o),
        "high": num(h),
        "low": num(l),
        "close": num(c),
        "delay_min": round(max(0.0, delay_min), 1),
        "source": source,
    }


def feed_is_alive(symbol: str, store=None) -> bool:
    """True when this symbol's real-time source is connected (also when its market is closed)."""
    return time.time() - (store or get_store()).alive_at(symbol) < FEED_ALIVE_SECONDS


def _feed_live_payload(symbol: str) -> dict | None:
    """Newest 1-minute candle from the real-time feed, or None when the feed is not running."""
    asset = get_asset(symbol)
    if asset is None:
        return None
    store = get_store()
    last = store.last(asset.symbol)
    if last is None or not feed_is_alive(asset.symbol, store):
        return None
    age_min = (time.time() - last["tick_ms"] / 1000) / 60
    bar_time = pd.Timestamp(last["t"], unit="s", tz="UTC").tz_convert(asset.tz)
    # Gold on a weekend: the feed runs but gold has no ticks -> delay grows -> "Market closed"
    return _bar_payload(bar_time, last["open"], last["high"], last["low"], last["price"],
                        age_min if age_min > 1 else 0.0, "live")


def _fetch_live_payload(symbol: str) -> dict:
    """Fallback when the feed is down: BTC from Binance (real time), others from Yahoo (delayed)."""
    asset = get_asset(symbol)
    if asset is not None and asset.binance:
        try:
            bar = load_binance(asset.binance, "1m", candles=1).iloc[-1]
            bar_time = bar.name.tz_convert(asset.tz)
            age_min = (pd.Timestamp.now(tz="UTC") - bar.name).total_seconds() / 60 - 1
            return _bar_payload(bar_time, bar["Open"], bar["High"], bar["Low"], bar["Close"],
                                age_min, "binance")
        except DataError:
            pass
    bar = load_live_bar(symbol, basis=get_basis(symbol))
    bar_time = bar.name
    now = pd.Timestamp.now(tz=bar_time.tz) if bar_time.tzinfo else pd.Timestamp.now()
    return _bar_payload(bar_time, bar["Open"], bar["High"], bar["Low"], bar["Close"],
                        (now - bar_time).total_seconds() / 60 - 1, "delayed")


def get_live_payload(
    symbol: str,
    refresh: bool = False,
    cache: SharedCache | None = None,
    allow_background: bool = True,
) -> dict:
    symbol = validate_symbol(symbol)
    payload = _feed_live_payload(symbol)
    if payload is not None:
        return payload
    cache = cache or get_cache()
    return cache.get_or_fetch(
        f"live:{symbol}",
        max_age=config.LIVE_CACHE_SECONDS,
        fetcher=lambda: _fetch_live_payload(symbol),
        refresh=refresh,
        stale_max_age=300,
        allow_background=allow_background,
    )


def chart_candles(df, times):
    return [
        {"time": t, "open": num(o), "high": num(h), "low": num(l), "close": num(c),
         "volume": num(v, 8) if done else None}
        for t, o, h, l, c, v, done in zip(times, df["Open"], df["High"], df["Low"], df["Close"],
                                          df.get("Volume", [None] * len(df)), df["closed"])
    ]


def build_data_payload(prices: pd.DataFrame, settings: Settings) -> dict:
    """Compute the full /api/data JSON payload from a prices DataFrame."""
    tf = settings.timeframe
    df = generate_signals(prices, settings)
    try:
        last = last_closed_candle(df)
    except ValueError as exc:
        raise ValueError("No closed candles yet - try again later.") from exc

    result = run_backtest(df, settings)
    comparison = None
    checks = None
    if settings.symbol == "BTCUSD" and tf == "5m" and "Volume" in df:
        confirmation = btc_confirmations(df)
        current = confirmation.iloc[-1]
        checks = {"m15": int(current.trend_15), "h1": int(current.trend_60),
                  "volume": num(current.relative_volume)}
        # Both replays start flat after the same 50-hour warm-up.
        if len(confirmation) > 612 and pd.notna(current.relative_volume):
            start = confirmation.index[612]
            sample = df.loc[start:]
            filtered = confirmed_entries(sample, confirmation)
            comparison = {"from": text_time(start, tf), "rows": []}
            for candidate in (sample, filtered):
                stats = run_backtest(candidate, settings)
                comparison["rows"].append({
                    "trades": stats.num_trades, "win": num(stats.win_rate, 1),
                    "total": num(stats.total_r), "drawdown": num(stats.max_drawdown_r),
                })
    open_t = result.open_trade

    signal = None
    if open_t:
        signal = {
            "side": SIGNAL_NAMES[open_t["side"]],
            "time": text_time(open_t["time"], tf),
            "entry": num(open_t["entry"]),
            "sl": num(open_t["sl"]),
            "tp": num(open_t["tp"]),
            "lots": num(open_t["lots"], 6 if settings.symbol == "BTCUSD" else 2),
            "active": True,
        }
    elif not result.trades.empty:
        lt = result.trades.iloc[-1]
        signal = {
            "side": lt["side"],
            "time": text_time(lt["date"], tf),
            "entry": num(lt["entry"]),
            "exit": num(lt["exit"]),
            "reason": lt["reason"],
            "r": num(lt["result_r"]),
            "exit_time": text_time(lt["exit_date"], tf),
            "active": False,
        }

    now_status = market_status(last, settings, open_t["side"] if open_t else None)
    # Khmer text for the website's language switch (same sentences as the Telegram bot)
    km_title, km_lines = messages._status_km(now_status, settings)
    now_status["title_km"] = km_title.split(" ", 1)[-1]   # drop the leading emoji, like the English title
    now_status["lines_km"] = km_lines

    if open_t:
        entry = df.loc[open_t["time"]]
        direction = "above" if open_t["side"] == BUY else "below"
        now_status["lines"].append(
            f"At entry, EMA {settings.ema_fast} crossed {direction} EMA {settings.ema_slow}. "
            f"Price and EMA {settings.ema_trend} were {direction} EMA {settings.ema_long}. "
            f"RSI was {entry['rsi']:.1f}."
        )
        cross_km, side_km = ("កាត់ឡើងលើ", "លើ") if open_t["side"] == BUY else ("កាត់ចុះក្រោម", "ក្រោម")
        km_lines.append(
            f"ពេលចូល EMA {settings.ema_fast} បាន{cross_km} EMA {settings.ema_slow}។ "
            f"តម្លៃ និង EMA {settings.ema_trend} នៅ{side_km} EMA {settings.ema_long}។ "
            f"RSI គឺ {entry['rsi']:.1f}។"
        )
    elif now_status["code"] in ("WAIT_UP", "WAIT_DOWN"):
        direction = "above" if now_status["code"] == "WAIT_UP" else "below"
        low, high = ((settings.buy_rsi_min, settings.buy_rsi_max) if direction == "above"
                     else (settings.sell_rsi_min, settings.sell_rsi_max))
        now_status["lines"].append(
            f"EMA {settings.ema_fast} is {last['ema_fast']:,.2f} and EMA {settings.ema_slow} "
            f"is {last['ema_slow']:,.2f}. "
            f"A new entry needs a fresh cross {direction} EMA {settings.ema_slow} "
            f"with RSI between {low:g} and {high:g}. Current RSI is {last['rsi']:.1f}."
        )
        cross_km = "កាត់ឡើងលើ" if direction == "above" else "កាត់ចុះក្រោម"
        km_lines.append(
            f"ឥឡូវ EMA {settings.ema_fast} = {last['ema_fast']:,.2f} និង EMA {settings.ema_slow} = {last['ema_slow']:,.2f}។ "
            f"ចំណុចចូលថ្មីត្រូវការ EMA {settings.ema_fast} {cross_km} EMA {settings.ema_slow} ម្ដងទៀត "
            f"ហើយ RSI នៅចន្លោះ {low:g} ដល់ {high:g}។ RSI ឥឡូវ {last['rsi']:.1f}។"
        )

    times = [chart_time(t) for t in df.index]
    candles = chart_candles(df, times)

    def line(column):
        return [
            {"time": t, "value": num(v)} if not math.isnan(v) else {"time": t}
            for t, v in zip(times, df[column])
        ]

    positions = [
        {
            "side": r["side"],
            "t1": chart_time(r["date"]),
            "t2": chart_time(r["exit_date"]),
            "entry": r["entry"],
            "sl": r["sl"],
            "tp": r["tp"],
            "exit": r["exit"],
            "reason": r["reason"],
            "r": r["result_r"],
        }
        for _, r in result.trades.iterrows()
    ]
    if open_t:
        positions.append(
            {
                "side": SIGNAL_NAMES[open_t["side"]],
                "t1": chart_time(open_t["time"]),
                "t2": None,
                "entry": num(open_t["entry"]),
                "sl": num(open_t["sl"]),
                "tp": num(open_t["tp"]),
                "exit": None,
                "reason": "OPEN",
                "r": None,
            }
        )

    taken = set(result.trades["date"]) | ({open_t["time"]} if open_t else set())
    markers = []
    for t, row in df[df["signal"] != NONE].iterrows():
        if t in taken:
            continue
        is_buy = row["signal"] == BUY
        markers.append(
            {
                "time": chart_time(t),
                "position": "belowBar" if is_buy else "aboveBar",
                "shape": "arrowUp" if is_buy else "arrowDown",
                "side": "BUY" if is_buy else "SELL",
            }
        )

    equity = [{"time": chart_time(df.index[0]), "value": 0.0}]
    equity += [{"time": chart_time(t), "value": num(v, 3)} for t, v in result.equity.items()]
    trades = [
        {
            "date": text_time(r["date"], tf),
            "side": r["side"],
            "entry": r["entry"],
            "sl": r["sl"],
            "tp": r["tp"],
            "exit": r["exit"],
            "reason": r["reason"],
            "r": r["result_r"],
        }
        for _, r in result.trades.iloc[::-1].iterrows()
    ]

    outcome = {r["date"]: (r["reason"], r["result_r"]) for _, r in result.trades.iterrows()}
    recent = []
    for t, row in df[df["signal"] != NONE].iloc[::-1].head(12).iterrows():
        if t in outcome:
            status, r_value = outcome[t]
        elif result.open_trade and result.open_trade["time"] == t:
            status, r_value = "Open", None
        else:
            status, r_value = "Skipped", None
        recent.append(
            {
                "time": text_time(t, tf),
                "side": SIGNAL_NAMES[int(row["signal"])],
                "entry": num(row["Close"]),
                "status": status,
                "r": r_value,
            }
        )

    price_now = float(df["Close"].iloc[-1])
    older = df["Close"][df.index <= df.index[-1] - pd.Timedelta(days=1)]
    ref_price = float(older.iloc[-1]) if len(older) else float(df["Close"].iloc[0])

    asset = get_asset(settings.symbol)
    return {
        "symbol": settings.symbol,
        "tz": "UTC" if asset and asset.tz == "UTC" else "New York",
        "ref_price": num(ref_price),
        "recent_signals": recent,
        "status": now_status,
        "timeframe": tf,
        "timeframe_label": TIMEFRAMES[tf]["label"],
        "candle_seconds": int(TIMEFRAMES[tf]["candle"].total_seconds()),
        "signal": signal,
        "metrics": {
            "btcSource": prices.attrs.get("btc_source"),
            "received": prices.attrs.get("received"),
            "btcClosedAt": int(last.name.timestamp() + TIMEFRAMES[tf]["candle"].total_seconds()) if settings.symbol == "BTCUSD" else None,
            "btcCost": settings.sizing_cost if settings.symbol == "BTCUSD" else None,
            "confirmation": checks,
            "price": num(price_now),
            "change": num(price_now - ref_price),
            "change_pct": num((price_now / ref_price - 1) * 100, 2),
            "trend": last["trend"],
            "rsi": num(last["rsi"], 1),
            "atr": num(last["atr"]),
            "last_closed": text_time(last.name, tf),
            "lots_now": position_size(
                settings.account_size,
                settings.risk_pct,
                settings.sl_atr_mult * float(last["atr"]) + settings.sizing_cost,
                lot_size(settings.symbol),
            ),
        },
        "chart": {
            "candles": candles,
            "marketStructure": market_structure(candles, df["closed"]),
            "structure": chart_structure(candles, df["closed"]),
            "patterns": scan_patterns(candles, df["closed"]),
            "ema_fast": line("ema_fast"),
            "ema_slow": line("ema_slow"),
            "ema_long": line("ema_long"),
            "rsi": line("rsi"),
            "markers": markers,
            "positions": positions,
        },
        "backtest": {
            "comparison": comparison,
            "btcCost": settings.sizing_cost if settings.symbol == "BTCUSD" else None,
            "trades": result.num_trades,
            "win_rate": num(result.win_rate, 1),
            "total_r": num(result.total_r),
            "avg_r": num(result.avg_r, 3),
            "max_dd": num(result.max_drawdown_r),
            "from": text_time(df.index[0], tf),
            "to": text_time(df.index[-1], tf),
            "candles": len(df),
            "equity": equity,
            "list": trades,
            "open_trade": (
                f"{SIGNAL_NAMES[result.open_trade['side']]} from "
                f"{text_time(result.open_trade['time'], tf)}"
            )
            if result.open_trade
            else None,
        },
    }


def _data_cache_key(settings: Settings) -> str:
    return (
        f"data:v6:{settings.symbol}:{settings.timeframe}:{settings.account_size}:"
        f"{settings.risk_pct}:{settings.sl_atr_mult}:{settings.tp_atr_mult}:"
        f"{settings.cost}:{int(settings.exit_on_cross)}"
    )


def get_data_payload(
    settings: Settings,
    refresh: bool = False,
    cache: SharedCache | None = None,
    allow_background: bool = True,
) -> dict:
    """Return cached /api/data payload when fresh or stale, or compute from prices."""
    cache = cache or get_cache()
    prices_key = f"prices:{settings.symbol}:{settings.timeframe}"
    data_key = _data_cache_key(settings)
    max_age = prices_max_age(settings.timeframe)

    if not refresh:
        prices_entry = cache.get_with_ts(prices_key)
        data_entry = cache.get_entry(data_key)
        if prices_entry is not None and data_entry is not None:
            _, prices_age, prices_ts = prices_entry
            stored, _ = data_entry
            if isinstance(stored, dict) and stored.get("prices_ts") == prices_ts:
                if prices_age <= max_age:
                    return stored["payload"]
                if prices_age <= config.STALE_MAX_AGE_SECONDS:
                    if allow_background:
                        get_prices(
                            settings.symbol,
                            settings.timeframe,
                            refresh=False,
                            cache=cache,
                            allow_background=True,
                        )
                    return stored["payload"]

    prices = get_prices(
        settings.symbol,
        settings.timeframe,
        refresh=refresh,
        cache=cache,
        allow_background=allow_background,
    )
    prices_entry = cache.get_with_ts(prices_key)
    prices_ts = prices_entry[2] if prices_entry is not None else time.time()
    payload = build_data_payload(prices, settings)
    cache.set(data_key, {"prices_ts": prices_ts, "payload": payload})
    return payload


def build_analysis_payload(
    settings: Settings,
    refresh: bool = False,
    cache: SharedCache | None = None,
    allow_background: bool = True,
) -> dict:
    """Download/read components in parallel if cold and assemble /api/analysis payload."""
    cache = cache or get_cache()
    symbol = settings.symbol
    errors = []

    with ThreadPoolExecutor(max_workers=4, thread_name_prefix="analysis-fetch") as pool:
        tf_futures = {
            tf: pool.submit(get_prices, symbol, tf, refresh, cache, allow_background)
            for tf in ANALYSIS_TIMEFRAMES
        }
        daily_future = pool.submit(get_daily, symbol, refresh, cache, allow_background)
        markets_future = pool.submit(get_markets, refresh, cache, allow_background)

        rows, rating_1h = [], None
        for tf in ANALYSIS_TIMEFRAMES:
            try:
                signals = generate_signals(
                    tf_futures[tf].result(), settings.with_changes(timeframe=tf)
                )
                row = analysis.timeframe_summary(signals)
                if row["last_signal"]:
                    row["last_signal"]["time"] = text_time(row["last_signal"]["time"], tf)
                rows.append({"timeframe": tf, "label": TIMEFRAMES[tf]["label"], **row})
                if tf == "1h":
                    rating_1h = analysis.technical_rating(signals[signals["closed"]])
            except (DataError, ValueError) as exc:
                errors.append(f"{tf}: {exc}")

        levels = stats = None
        daily = None
        try:
            daily = daily_future.result()
            price = float(daily["Close"].iloc[-1])
            asset = get_asset(symbol)
            today_closed = False if asset and asset.always_open else _last_daily_candle_closed(
                daily.index[-1].tz_localize(EXCHANGE_TZ),
                weekly=False,
                now_ny=pd.Timestamp.now(tz=EXCHANGE_TZ),
            )
            levels = analysis.key_levels(daily, price, last_closed=today_closed)
            stats = analysis.statistics(daily)
        except (DataError, ValueError) as exc:
            errors.append(f"daily: {exc}")

        markets = []
        if daily is not None:
            try:
                closes = markets_future.result()
                markets = analysis.related_markets(
                    daily["Close"], closes, analysis.related_for(symbol))
            except DataError as exc:
                errors.append(f"markets: {exc}")

    if not rows and levels is None:
        raise DataError("Could not load any data. " + "; ".join(errors))

    asset = get_asset(symbol)
    tz = asset.tz if asset else EXCHANGE_TZ
    return {
        "symbol": symbol,
        "tz": "UTC" if tz == "UTC" else "New York",
        "updated": pd.Timestamp.now(tz=tz).strftime("%Y-%m-%d %H:%M"),
        "rating": rating_1h,
        "rating_timeframe": "1 hour",
        "timeframes": rows,
        "bias": analysis.overall_bias(rows),
        "levels": levels,
        "stats": stats,
        "markets": markets,
        "errors": errors,
    }


def get_analysis_payload(
    settings: Settings,
    refresh: bool = False,
    cache: SharedCache | None = None,
    allow_background: bool = True,
) -> dict:
    """Return cached /api/analysis JSON payload (stale-while-revalidate enabled)."""
    cache = cache or get_cache()
    key = f"analysis:{settings.symbol}:{settings.sl_atr_mult}:{settings.tp_atr_mult}"
    return cache.get_or_fetch(
        key,
        max_age=config.ANALYSIS_CACHE_SECONDS,
        fetcher=lambda: build_analysis_payload(
            settings, refresh=refresh, cache=cache, allow_background=allow_background
        ),
        refresh=refresh,
        stale_max_age=config.STALE_MAX_AGE_SECONDS,
        allow_background=allow_background,
    )
