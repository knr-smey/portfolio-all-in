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


def _closed_bars(candles, closed, limit):
    bars = [bar for bar, done in zip(candles, closed) if done][-limit:]
    start = 0
    for i, bar in enumerate(bars):
        if any(bar[field] is None for field in ("open", "high", "low", "close")):
            # Do not join formations across missing data.
            start = i + 1
    return bars[start:]


def scan_patterns(candles, closed):
    bars = _closed_bars(candles, closed, 60)
    shape = _candle_shape(bars)
    return {"shape": {"name": shape[0], "detail": shape[1], "time": bars[-1]["time"]} if shape else None,
            "formation": _formation(bars)}


def _boundary(a, b):
    slope = (b[1] - a[1]) / (b[0] - a[0])
    return lambda i: a[1] + slope * (i - a[0])


def _segment(bars, start, end, line):
    return [{"time": bars[i]["time"], "value": round(line(i), 8)} for i in (start, end)]


def _consolidation(bars, swings, unit):
    """Fit two boundaries to alternating pivots, then check subsequent closes."""
    last = len(bars) - 1
    for stop in range(len(swings), 3, -1):
        group = swings[stop-4:stop]
        start, end = group[0][0], group[-1][0]
        if last - end > 10:
            break
        if end - start < 7:
            continue
        upper = _boundary(*(p for p in group if p[2] == 1))
        lower = _boundary(*(p for p in group if p[2] == -1))
        width = upper(start) - lower(start)
        remaining = upper(end) - lower(end)
        if width < unit or remaining < .5 * unit:
            continue
        if any(bars[j]["high"] > upper(j) + unit * .35 or bars[j]["low"] < lower(j) - unit * .35
               for j in range(start, end+1)):
            continue
        rise = (lower(end) - lower(start)) / width
        fall = (upper(start) - upper(end)) / width
        # A continuation pattern needs a distinct impulse into its first extreme.
        move = group[0][1] - bars[max(0, start-8)]["close"]
        pole = start >= 4 and abs(move) >= max(3 * unit, 1.5 * width) and move * group[0][2] > 0
        direction = "Bull" if move > 0 else "Bear"
        if rise + fall >= .25 and min(rise, fall) >= -.10:
            if min(rise, fall) > .10:
                name = f"{direction} pennant" if pole else "Symmetrical triangle"
            else:
                name = "Ascending triangle" if rise > fall else "Descending triangle"
        elif pole and abs(rise + fall) <= .20 and rise * move < 0 < fall * move:
            if abs(rise) * width > abs(move) * .65:
                continue
            name = f"{direction} flag"
        else:
            continue

        status = "Forming"
        for j in range(end+1, last+1):
            if upper(j) <= lower(j):
                break
            close = bars[j]["close"]
            if close > upper(j) or close < lower(j):
                if j < last - 5:
                    break
                up = close > upper(j)
                level = upper(j) if up else lower(j)
                if any((b["close"] - level) * (1 if up else -1) <= 0 for b in bars[j+1:]):
                    break
                status = "Breakout up" if up else "Breakout down"
                return _outline(bars, name, status, start, j, upper, lower)
        else:
            return _outline(bars, name, status, start, last, upper, lower)
    return None


def _outline(bars, name, status, start, end, upper, lower):
    lines = [_segment(bars, start, end, line) for line in (upper, lower)]
    if name.endswith(("flag", "pennant")):
        origin = max(0, start-8)
        lines.append([{"time": bars[origin]["time"], "value": bars[origin]["close"]},
                      {"time": bars[start]["time"], "value": bars[start]["high" if name.startswith("Bull") else "low"]}])
    return {"name": name, "status": status, "lines": lines}


def chart_structure(candles, closed):
    """Selected timeframe only. Never inspect a forming bar or bridge missing OHLC data."""
    bars = _closed_bars(candles, closed, 120)
    if len(bars) < 8:
        return None
    recent = bars[-14:]
    unit = sum(b["high"] - b["low"] for b in recent) / len(recent)
    if unit <= 0:
        return None
    swings = _swings(bars)
    last = len(bars) - 1
    close = bars[-1]["close"]
    levels, trends, events = [], [], []
    for side in (1, -1):
        pivots = [p for p in swings if p[2] == side]
        # Keep the closest unbroken swing on each side of the current price.
        eligible = [p for p in pivots if (p[1] - close) * side >= 0 and
                    all((b["close"] - p[1]) * side <= 0 for b in bars[p[0]+1:])]
        if eligible:
            i, price, _ = min(eligible, key=lambda p: abs(p[1]-close))
            levels.append({"kind": "Resistance" if side == 1 else "Support", "time": bars[i]["time"],
                           "price": price, "radius": round(unit * .18, 8)})
        # Higher lows and lower highs. Drop lines that a later close has broken.
        for k in range(len(pivots)-1, 0, -1):
            a, b = pivots[k-1:k+1]
            if last - b[0] > 30:
                break
            if (a[1] - b[1]) * side < unit * .15 or b[0] - a[0] < 4:
                continue
            line = _boundary(a, b)
            if all((bars[j]["close"] - line(j)) * side <= .1 * unit for j in range(a[0], last+1)):
                trends.append({"rising": side == -1, "points": _segment(bars, a[0], last, line)})
                break
    # Mark recent range breaks and a reversal when price subsequently breaks the opposite side.
    previous = 0
    last_break = -20
    for i in range(20, len(bars)):
        window = bars[i-20:i]
        price = bars[i]["close"]
        side = 1 if price > max(b["high"] for b in window) else -1 if price < min(b["low"] for b in window) else 0
        if not side:
            continue
        # Group consecutive highs/lows but allow another breakout after consolidation.
        gap = i - last_break
        last_break = i
        if side == previous and gap < 8:
            continue
        reversal = previous == -side and gap <= 20
        if i >= last - 48:
            events.append({"time": bars[i]["time"], "up": side == 1,
                           "name": "Reversal" if reversal else "Breakout"})
        previous = side
    return {"levels": levels, "trends": trends, "events": events[-3:],
            "outline": _consolidation(bars, swings, unit)}
