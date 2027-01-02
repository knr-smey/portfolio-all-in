"""Shared closed-bar execution for ICT paper trades and offline replay."""
from decimal import Decimal, ROUND_DOWN

from ict import outcome

MODES = ("fixed", "structure", "breakeven", "partial", "trailing", "combined")
WINDOW = 1999  # Binance request of 2000 candles minus the forming candle


def prepare(signal, mode, cost):
    if mode not in MODES:
        raise ValueError("Unknown ICT exit mode")
    plan = dict(signal, management=mode, cost=cost)
    side = 1 if plan["side"] == "BUY" else -1
    entry = plan["entry"]
    if mode in ("structure", "combined"):
        plan["stop"], plan["target"] = signal["swing_stop"], signal["swing_target"]
    distance = side * (entry - plan["stop"])
    reward = side * (plan["target"] - entry)
    if distance <= 0 or reward <= 0 or min(plan["stop"], plan["target"]) <= 0:
        return None
    rr = (reward - cost) / (distance + cost)
    if rr < 1.25:
        return None
    # Reach +1R net of modeled costs. Stop updates take effect on the next bar.
    plan.update(initial_stop=plan["stop"], rr=round(rr, 3),
                tp1=entry + side * (distance + 2 * cost))
    return plan


def advance(plan, bars):
    """Mutate a plan with closed bars. Return (time, reason, fill, net USD)."""
    mode = plan.get("management", "fixed")
    side = 1 if plan["side"] == "BUY" else -1
    entry = Decimal(str(plan["entry"]))
    cost = Decimal(str(plan["cost"]))
    # Signal-only Telegram plans use fixed exits and never have a USD position.
    if plan.get("signal_only"):
        hit = outcome(plan, (bar[:4] for bar in bars if bar[0] > plan.get("processed", -1)))
        if not hit:
            return None
        t, reason, fill = hit
        distance = abs(entry - Decimal(str(plan["initial_stop"])))
        plan["result_r"] = float(((Decimal(str(fill)) - entry) * side - cost) / (distance + cost))
        return t, reason, fill, None
    qty = Decimal(plan["quantity"])

    def value(price, size):
        return ((Decimal(str(price)) - entry) * side - cost) * size

    for bar in bars:
        t, _, high, low, close = bar
        if t <= plan.get("processed", -1):
            continue
        plan["processed"] = t
        hit = outcome(plan, [bar[:4]])
        # An ambiguous candle always hits the existing stop before any target.
        if mode in ("partial", "combined", "breakeven", "trailing") and not plan.get("armed"):
            if (not hit or hit[1] != "SL") and (high >= plan["tp1"] if side > 0 else low <= plan["tp1"]):
                plan["armed"] = True
                if mode in ("partial", "combined"):
                    step = Decimal(plan.get("step", "0.000001"))
                    half = (qty / 2 / step).to_integral_value(rounding=ROUND_DOWN) * step
                    plan.update(partial_qty=str(half), realized=str(value(plan["tp1"], half)))
        if hit:
            _, reason, fill = hit
            remaining = qty - Decimal(plan.get("partial_qty", "0"))
            pnl = Decimal(plan.get("realized", "0")) + value(fill, remaining)
            return t, reason, fill, pnl
        if mode in ("trailing", "combined"):
            plan["recent"] = (plan.get("recent", []) + [float(low if side > 0 else high)])[-3:]
        if plan.get("armed") and mode != "partial":
            next_stop = plan["stop"]
            if mode in ("breakeven", "combined"):
                level = float(entry + side * cost)
                if side * (level - next_stop) > 0:
                    next_stop = level
            if mode in ("trailing", "combined") and len(plan["recent"]) == 3:
                level = (min if side > 0 else max)(plan["recent"])
                if side * (level - next_stop) > 0:
                    next_stop = level
            if side * (close - next_stop) > 0:
                plan["stop"] = next_stop
    return None
