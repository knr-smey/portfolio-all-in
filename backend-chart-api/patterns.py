"""Descriptive overlays only. Never used to place trades or calculate returns."""


def _candle_shape(bars):
    if len(bars) < 3:
        return None
    a, b, c = bars[-3:]
    body = abs(c["close"] - c["open"])
    height = c["high"] - c["low"]
    if height <= 0:
        return None
    if body <= height * .1:
        return "Doji", "Open and close are within 10% of the candle range."
    for sign, direction in [(1, "Bullish"), (-1, "Bearish")]:
        def change(bar):
            return sign * (bar["close"] - bar["open"])

        if change(c) <= 0:
            continue
        if (change(a) < 0 and abs(change(b)) < abs(change(a)) / 3
                and sign * (b["close"] - a["close"]) <= 0
                and sign * (c["close"] - (a["open"] + a["close"]) / 2) > 0):
            name = "Morning star" if sign == 1 else "Evening star"
            return name, "After a small middle body, price reversed past the first body’s midpoint."
        if (change(b) < 0 and sign * (c["open"] - b["close"]) <= 0
                and sign * (c["close"] - b["open"]) >= 0 and body > abs(change(b))):
            return f"{direction} engulfing", "The latest body covers the previous opposite body."
    lower = min(c["open"], c["close"]) - c["low"]
    upper = c["high"] - max(c["open"], c["close"])
    if lower >= 2 * body and upper <= body / 2 and a["close"] > b["close"] > c["low"]:
        return "Hammer", "After a decline, the lower wick is at least twice the body."
    if upper >= 2 * body and lower <= body / 2 and a["close"] < b["close"] < c["high"]:
        return "Shooting star", "After a rise, the upper wick is at least twice the body."
    return None


def _swings(bars):
    # Require two completed neighbours on each side. Ignore ambiguous outside bars.
    swings = []
    for i in range(2, len(bars) - 2):
        neighbours = bars[i-2:i] + bars[i+1:i+3]
        high = bars[i]["high"] > max(b["high"] for b in neighbours)
        low = bars[i]["low"] < min(b["low"] for b in neighbours)
        if high == low:
            continue
        side = 1 if high else -1
        price = bars[i]["high" if high else "low"]
        if swings and swings[-1][2] == side:
            if side * (price - swings[-1][1]) <= 0:
                continue
            swings.pop()
        swings.append((i, price, side))
    return swings


def _formation(bars):
    swings = _swings(bars)
    for end in range(len(swings), 2, -1):
        i, price, side = swings[end - 1]
        if i < len(bars) - 16:
            break
        # Mirror bottoms to apply the same neckline and symmetry tests.
        for size in (5, 3):
            if end < size:
                continue
            group = swings[end-size:end]
            start, first, _ = group[0]
            if i - start < 6:
                continue
            levels = [side * p for _, p, _ in group]
            depth = min(levels[0], levels[-1]) - max(levels[1::2])
            if depth <= 0 or abs(first - price) > depth * .25:
                continue
            if size == 5:
                if levels[2] < max(levels[0], levels[4]) + depth * .25:
                    continue
                if abs(levels[1] - levels[3]) > depth * .35:
                    continue
                name = "Head and shoulders" if side == 1 else "Inverse head and shoulders"
            else:
                name = "Double top" if side == 1 else "Double bottom"
            neck = side * min(levels[1::2])
            # A close through the more conservative of the two troughs/peaks.
            cross = next((j for j in range(i+1, len(bars))
                          if side * (bars[j]["close"] - neck) < 0), None)
            if cross is None or cross < len(bars) - 6:
                continue
            if any(side * (b["close"] - neck) >= 0 for b in bars[cross+1:]):
                continue
            if any(side * b["close"] > max(levels) for b in bars[i+1:cross]):
                continue
            points = [{"time": bars[k]["time"], "value": p} for k, p, _ in group]
            points.append({"time": bars[cross]["time"], "value": bars[cross]["close"]})
            direction = "below" if side == 1 else "above"
            return {"name": name, "detail": f"Price closed {direction} {neck:,.2f} and stayed {direction} it.",
                    "points": points, "level": neck}
    return None


def scan_patterns(candles, closed):
    bars = [bar for bar, done in zip(candles, closed) if done][-60:]
    start = 0
    for i, bar in enumerate(bars):
        if any(bar[field] is None for field in ("open", "high", "low", "close")):
            # Do not join formations across missing data.
            start = i + 1
    bars = bars[start:]
    shape = _candle_shape(bars)
    return {"shape": {"name": shape[0], "detail": shape[1], "time": bars[-1]["time"]} if shape else None,
            "formation": _formation(bars)}
