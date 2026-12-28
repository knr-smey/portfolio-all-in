"""
indicators.py - EMA, RSI and ATR.

RSI and ATR use Wilder smoothing (the original method by J. Welles Wilder),
which is an exponential average with alpha = 1 / period.
"""
import numpy as np
import pandas as pd


def ema(series: pd.Series, period: int) -> pd.Series:
    """Exponential moving average. The first (period - 1) values are NaN."""
    return series.ewm(span=period, adjust=False, min_periods=period).mean()


def wilder(series: pd.Series, period: int) -> pd.Series:
    """Wilder smoothing = EMA with alpha 1/period."""
    return series.ewm(alpha=1 / period, adjust=False, min_periods=period).mean()


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Relative Strength Index, always between 0 and 100."""
    change = close.diff()
    gain = change.clip(lower=0)       # positive moves only
    loss = -change.clip(upper=0)      # negative moves as positive numbers

    avg_gain = wilder(gain, period)
    avg_loss = wilder(loss, period)

    rs = avg_gain / avg_loss
    result = 100 - 100 / (1 + rs)

    # Special cases: no losses -> RSI 100, no movement at all -> RSI 50
    result = result.where(avg_loss != 0, 100.0)
    result = result.where(~((avg_gain == 0) & (avg_loss == 0)), 50.0)
    result[avg_gain.isna()] = np.nan  # keep warm-up period empty
    return result


def atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """Average True Range (how much price moves per candle, in $)."""
    prev_close = close.shift(1)
    true_range = pd.concat(
        [
            high - low,
            (high - prev_close).abs(),
            (low - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return wilder(true_range, period)


def sma(series: pd.Series, period: int) -> pd.Series:
    """Simple moving average."""
    return series.rolling(period, min_periods=period).mean()


def macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    """MACD line, signal line and histogram."""
    line = ema(close, fast) - ema(close, slow)
    sig = line.ewm(span=signal, adjust=False, min_periods=signal).mean()
    return pd.DataFrame({"macd": line, "signal": sig, "hist": line - sig})


def bollinger(close: pd.Series, period: int = 20, width: float = 2.0) -> pd.DataFrame:
    """Bollinger Bands: middle = SMA, upper/lower = middle +/- width x std."""
    mid = sma(close, period)
    std = close.rolling(period, min_periods=period).std(ddof=0)
    return pd.DataFrame({"mid": mid, "upper": mid + width * std, "lower": mid - width * std})


def stochastic(high: pd.Series, low: pd.Series, close: pd.Series,
               k_period: int = 14, d_period: int = 3) -> pd.DataFrame:
    """Stochastic %K (where the close sits in the recent range, 0-100) and %D."""
    lowest = low.rolling(k_period, min_periods=k_period).min()
    highest = high.rolling(k_period, min_periods=k_period).max()
    span = (highest - lowest).replace(0, np.nan)
    k = (100 * (close - lowest) / span).fillna(50.0).where(lowest.notna())
    return pd.DataFrame({"k": k, "d": k.rolling(d_period, min_periods=d_period).mean()})


def adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.DataFrame:
    """Average Directional Index (trend strength) with +DI and -DI (trend direction)."""
    up_move = high.diff()
    down_move = -low.diff()
    plus_dm = up_move.where((up_move > down_move) & (up_move > 0), 0.0)
    minus_dm = down_move.where((down_move > up_move) & (down_move > 0), 0.0)
    atr_value = atr(high, low, close, period).replace(0, np.nan)
    plus_di = 100 * wilder(plus_dm, period) / atr_value
    minus_di = 100 * wilder(minus_dm, period) / atr_value
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
    return pd.DataFrame({"adx": wilder(dx, period), "plus_di": plus_di, "minus_di": minus_di})


def cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> pd.Series:
    """Commodity Channel Index: distance from the average price, in mean deviations."""
    typical = (high + low + close) / 3
    mean = typical.rolling(period, min_periods=period).mean()
    mad = typical.rolling(period, min_periods=period).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    return (typical - mean) / (0.015 * mad.replace(0, np.nan))


def add_indicators(df: pd.DataFrame, settings) -> pd.DataFrame:
    """Return a copy of df with all indicator columns added."""
    df = df.copy()
    close = df["Close"]
    df["ema_fast"] = ema(close, settings.ema_fast)     # EMA 9
    df["ema_slow"] = ema(close, settings.ema_slow)     # EMA 21
    df["ema_trend"] = ema(close, settings.ema_trend)   # EMA 50
    df["ema_long"] = ema(close, settings.ema_long)     # EMA 200
    df["rsi"] = rsi(close, settings.rsi_period)
    df["atr"] = atr(df["High"], df["Low"], close, settings.atr_period)
    return df
