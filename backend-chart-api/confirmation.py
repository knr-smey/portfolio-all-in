"""BTC 5m EMA entry comparison. Higher bars are available only at their close."""
import pandas as pd

from indicators import ema


def btc_confirmations(frame):
    closed = frame.loc[frame["closed"]].copy()
    closed.index = closed.index + pd.Timedelta(minutes=5)
    result = pd.DataFrame(index=closed.index)
    for minutes in (15, 60):
        groups = closed["Close"].resample(f"{minutes}min", closed="right", label="right")
        price = groups.last().where(groups.count() == minutes // 5)
        fast, slow = ema(price, 20), ema(price, 50)
        direction = (fast > slow).astype(int) - (fast < slow).astype(int)
        complete = price.rolling(50).count().eq(50)
        result[f"trend_{minutes}"] = direction.where(complete, 0).reindex(closed.index, method="ffill")
    volume = closed["Volume"]
    average = volume.shift().rolling(20).mean()
    continuous = closed.index.to_series().diff(20).eq(pd.Timedelta(minutes=100))
    result["relative_volume"] = volume.div(average.where(continuous & (average > 0)))
    result.index = result.index - pd.Timedelta(minutes=5)
    return result


def confirmed_entries(frame, checks):
    """Keep the original exit crossovers, even when entry confirmation fails."""
    ok = ((checks.trend_15 == checks.trend_60) & (checks.relative_volume > 1))
    direction = checks.trend_15.where(ok, 0).reindex(frame.index)
    filtered = frame.copy()
    filtered["signal"] = frame.signal.where(frame.signal == direction, 0)
    return filtered
