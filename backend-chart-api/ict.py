"""BTC ICT research model. All indices are candle opens in UTC."""
import numpy as np
import pandas as pd

from indicators import atr, ema, wilder

WEIGHTS = {"trend": 20, "sweep": 15, "structure": 15, "block": 10,
           "gap": 15, "volume": 10, "adx": 5, "reward": 10}


def trends(frame, minutes):
    closes = frame.Close.copy()
    closes.index += pd.Timedelta(minutes=minutes)
    directions = []
    for size in (15, 60, 240):
        groups = closes.resample(f"{size}min", closed="right", label="right")
        price = groups.last().where(groups.count() == size // minutes)
        direction = np.sign(ema(price, 9) - ema(price, 21))
        direction = direction.where(price.rolling(21).count() == 21, 0)
        directions.append(direction.reindex(closes.index, method="ffill").fillna(0).to_numpy())
    return np.where(np.abs(sum(directions)) == 3, directions[0], 0)


def strength(frame):
    up, down = frame.High.diff(), -frame.Low.diff()
    plus = wilder(up.where((up > down) & (up > 0), 0), 14)
    minus = wilder(down.where((down > up) & (down > 0), 0), 14)
    return wilder(100 * (plus - minus).abs() / (plus + minus).replace(0, np.nan), 14)


def setups(frame, minutes, cost, filters=None):
    """Yield first retests of a displacement's order block or gap, without future bars."""
    if minutes not in (5, 15):
        raise ValueError("ICT supports 5m and 15m")
    df = frame.loc[frame.closed]
    if len(df) < 50:
        return
    enabled = set(WEIGHTS if filters is None else filters) | {"structure", "reward"}
    maximum = sum(WEIGHTS[k] for k in enabled)
    trend = trends(df, minutes)
    adx = strength(df).to_numpy()
    volatility = atr(df.High, df.Low, df.Close, 14).to_numpy()
    volume = (df.Volume > df.Volume.shift().rolling(20).mean()).to_numpy()
    op, high, low, close = df[["Open", "High", "Low", "Close"]].to_numpy().T
    ceiling = df.High.shift().rolling(20).max().to_numpy()
    floor = df.Low.shift().rolling(20).min().to_numpy()
    midpoint = ((df.High.rolling(50).max() + df.Low.rolling(50).min()) / 2).to_numpy()
    continuous = df.index.to_series().diff(49).eq(pd.Timedelta(minutes=49 * minutes)).to_numpy()
    sweep = {1: -100, -1: -100}
    direction = 0
    active = None
    for i in range(49, len(df)):
        if not continuous[i]:
            active, direction = None, 0
            sweep = {1: -100, -1: -100}
            continue
        if low[i] < floor[i] < close[i]:
            sweep[1] = i
        if high[i] > ceiling[i] > close[i]:
            sweep[-1] = i
        side = 1 if close[i] > ceiling[i] else -1 if close[i] < floor[i] else 0
        if side:
            kind = "CHoCH" if direction == -side else "BOS"
            direction = side
            # Last opposite candle before the breakout, including its wicks.
            block = next(((low[j], high[j]) for j in range(i-1, i-11, -1)
                          if side * (close[j] - op[j]) < 0), None)
            active = (i, side, kind, block, i - sweep[side] <= 20)
            gap = None
        if not active:
            continue
        start, side, kind, block, swept = active
        if i - start > 20:
            active = None
            continue
        if i > start:
            hits = {}
            for key, zone in (("block", block), ("gap", gap)):
                if zone is None:
                    continue
                lo, hi = zone
                touched = low[i] <= hi if side > 0 else high[i] >= lo
                if touched:
                    if (low[i] > lo and close[i] > hi if side > 0 else high[i] < hi and close[i] < lo):
                        hits[key] = zone
                    if key == "block":
                        block = None
                    else:
                        gap = None
            active = (start, side, kind, block, swept)
            if hits:
                active = None
                entry = float(close[i])
                if side * (entry - midpoint[i]) > 0:
                    continue
                edge = min(z[0] for z in hits.values()) if side > 0 else max(z[1] for z in hits.values())
                stop = round(float(edge - side * volatility[i] * .25), 2)
                distance = abs(entry - stop)
                target = round(entry + side * 2 * distance, 2)
                # Use the last ten completed bars for protection and the prior
                # 50-bar range extreme for the optional structure target.
                pivot = min(low[i-9:i+1]) if side > 0 else max(high[i-9:i+1])
                swing_stop = round(float(pivot - side * volatility[i] * .25), 2)
                swing_target = float(max(high[i-49:i+1]) if side > 0 else min(low[i-49:i+1]))
                if min(distance, stop, target) <= 0:
                    continue
                rr = (abs(target - entry) - cost) / (distance + cost)
                checks = dict(trend=trend[i] == side, sweep=swept, structure=True,
                              block="block" in hits, gap="gap" in hits, volume=volume[i],
                              adx=adx[i] >= 25, reward=rr >= 1.25)
                passed = [k for k in WEIGHTS if k in enabled and checks[k]]
                score = 100 * sum(WEIGHTS[k] for k in passed) // maximum
                yield i, dict(time=int(df.index[i].timestamp()), side="BUY" if side > 0 else "SELL",
                              entry=entry, stop=stop, target=target, score=score, passed=passed,
                              swing_stop=swing_stop, swing_target=swing_target,
                              structure=kind, rr=round(rr, 3), eligible=bool(checks["reward"]))
                continue
        if i - start <= 3 and gap is None and side * (close[i-1] - op[i-1]) > 0:
            lo, hi = (high[i-2], low[i]) if side > 0 else (high[i], low[i-2])
            if hi > lo:
                gap = (lo, hi)


def outcome(plan, bars):
    """Return the first exit, assuming SL first on ambiguous bars and gaps through stops."""
    buy = plan["side"] == "BUY"
    stop, target = plan["stop"], plan["target"]
    for t, o, h, l in bars:
        if l <= stop if buy else h >= stop:
            return t, "SL", float(min(stop, o) if buy else max(stop, o))
        if h >= target if buy else l <= target:
            return t, "TP", target
    return None
