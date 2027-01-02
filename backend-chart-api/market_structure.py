"""Closed-bar structure and FVG retests for the chart and Telegram."""
from patterns import _closed_bars


def _gap(bars, i, side):
    a, b, c = bars[i-2:i+1]
    low, high = (a["high"], c["low"]) if side == 1 else (c["high"], a["low"])
    if high <= low or side * (b["close"] - b["open"]) <= 0:
        return None
    return {"time": a["time"], "low": low, "high": high, "up": side == 1}


def _retest(gap, candle):
    """Consume the first touch, even if it does not confirm."""
    up = gap["up"]
    outside = candle["low"] > gap["high"] if up else candle["high"] < gap["low"]
    if outside:
        return "waiting"
    held = candle["low"] > gap["low"] if up else candle["high"] < gap["high"]
    reclaimed = candle["close"] > gap["high"] if up else candle["close"] < gap["low"]
    if not held or not reclaimed:
        return None
    entry = candle["close"]
    stop = gap["low" if up else "high"]
    target = round(entry + 2 * (entry - stop), 8)
    if target <= 0:
        return None
    return {"time": candle["time"], "side": "BUY" if up else "SELL",
            "entry": entry, "stop": stop, "target": target}


def market_structure(candles, closed, *, event_limit=8, replay=False):
    bars = _closed_bars(candles, closed, len(candles) if replay else 180)
    if len(bars) < 6:
        return None
    pivots, zones = {}, {}
    events, signals = [], []
    direction = 0
    last_break = None
    created = 0
    gap = plan = None
    for i in range(4, len(bars)):
        bar = bars[i]
        close = bar["close"]
        # Both right neighbours must have closed before the pivot is usable.
        pivot = bars[i-2]
        neighbours = bars[i-4:i-2] + bars[i-1:i+1]
        for side, key in ((1, "high"), (-1, "low")):
            price = pivot[key]
            if all(side * (price - b[key]) > 0 for b in neighbours):
                pivots[side] = (pivot["time"], price, False)
                edge = max(pivot["open"], pivot["close"]) if side == 1 else min(pivot["open"], pivot["close"])
                if edge != price:
                    zones[side] = {"time": pivot["time"], "low": min(price, edge),
                                   "high": max(price, edge), "up": side == -1}
            if side not in pivots:
                continue
            start, level, swept = pivots[side]
            if side * (close - level) > 0:
                name = "BOS"
                if direction == -side:
                    name = "MSS" if pivots.get(-side, (None, None, False))[2] else "CHoCH"
                direction, last_break = side, i
                del pivots[side]
                gap = plan = None
            elif not swept and side * (bar[key] - level) > 0 and side * (close - level) < 0:
                pivots[side] = (start, level, True)
                name = "Liquidity sweep"
            else:
                continue
            events.append({"start": start, "end": bar["time"], "price": level,
                           "name": name, "up": (side == 1) != (name == "Liquidity sweep")})

        for side, zone in list(zones.items()):
            invalid = close > zone["high"] if side == 1 else close < zone["low"]
            if invalid:
                del zones[side]
        if plan:
            if bar["low"] <= min(plan["stop"], plan["target"]) or bar["high"] >= max(plan["stop"], plan["target"]):
                gap = plan = None
            else:
                continue
        if gap:
            result = _retest(gap, bar) if i - created <= 20 else None
            if result == "waiting":
                continue
            if isinstance(result, dict):
                plan = result
                signals.append(plan)
                continue
            gap = None
        if last_break is not None and i - last_break <= 3:
            gap = _gap(bars, i, direction)
            created = i

    return {"events": events[-event_limit:], "zones": list(zones.values()), "gap": gap,
            "plan": plan, "signals": signals if replay else signals[-4:], "asOf": bars[-1]["time"]}
