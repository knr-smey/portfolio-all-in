"""
adapters.py - Where candles come from. One small class per data source.

Every adapter returns a DataFrame with a UTC index (the START of each candle), the columns
Open, High, Low, Close and "closed" (True when the candle has finished).

To add a source: write a class with a `candles(symbol, timeframe, start)` method and put it
in ADAPTERS. If a source needs an API key, read it with os.getenv and keep it in .env.
"""
import logging
import time

import pandas as pd
import requests

from learn.markets import TIMEFRAMES

log = logging.getLogger("learn.data")


class SourceError(Exception):
    """The data source did not give usable candles."""


def get_with_retry(url: str, params: dict, tries: int = 4, wait: float = 2):
    """Tries again after 2, 4 and 8 seconds, but not when the source says the request itself is wrong."""
    for attempt in range(1, tries + 1):
        try:
            res = requests.get(url, params=params, timeout=15)
            if res.status_code in (400, 401, 403, 404, 451):
                raise SourceError(f"{url} refused the request ({res.status_code}): {res.text[:200]}")
            res.raise_for_status()
            return res.json()
        except (requests.RequestException, ValueError) as exc:
            if attempt == tries:
                raise SourceError(f"{url} failed {tries} times: {exc}") from exc
            log.warning("Try %s of %s failed (%s), trying again", attempt, tries, exc)
            time.sleep(wait * 2 ** (attempt - 1))


class BinanceVision:
    """
    Public market data only (no account, no key, no trading): https://data-api.binance.vision
    Licence: CC BY-NC-SA 4.0. Free educational use with credit. Selling signals made
    with this data is NOT allowed. Terms: https://data.binance.vision/Binance_Vision-Terms_of_Use.pdf
    """
    URL = "https://data-api.binance.vision/api/v3/klines"
    PAGE = 1000

    def candles(self, symbol: str, timeframe: str, start: pd.Timestamp) -> pd.DataFrame:
        length = TIMEFRAMES[timeframe]
        rows, since = [], int(start.timestamp() * 1000)
        while True:
            page = get_with_retry(self.URL, {"symbol": symbol, "interval": timeframe, "limit": self.PAGE, "startTime": since})
            rows += page
            if len(page) < self.PAGE:
                break
            since = int(page[-1][0]) + 1
        if not rows:
            raise SourceError(f"No candles for {symbol}")
        df = pd.DataFrame([r[:5] for r in rows], columns=["t", "Open", "High", "Low", "Close"])
        df.index = pd.to_datetime(df.pop("t").astype("int64"), unit="ms", utc=True)
        df.index.name = None
        df = df.astype(float)
        # A few seconds of patience, so the final numbers of the candle are in
        df["closed"] = df.index + length + pd.Timedelta(seconds=5) <= pd.Timestamp.now(tz="UTC")
        return df


ADAPTERS = {"binance_vision": BinanceVision()}


def check_candles(df: pd.DataFrame) -> pd.DataFrame:
    """Stops on broken data instead of trading on it."""
    prices = df[["Open", "High", "Low", "Close"]]
    if not df.index.is_monotonic_increasing or df.index.has_duplicates:
        raise SourceError("Candles are not in order")
    if prices.isna().any().any() or (prices <= 0).any().any():
        raise SourceError("Candles with missing or zero prices")
    if (df["High"] < prices.max(axis=1)).any() or (df["Low"] > prices.min(axis=1)).any():
        raise SourceError("Candles with a high or low that can't be right")
    return df


def load_candles(market, start: pd.Timestamp) -> pd.DataFrame:
    source = market.source
    return check_candles(ADAPTERS[source["adapter"]].candles(source["symbol"], market.timeframe, start))
