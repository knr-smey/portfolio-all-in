"""FVG Telegram notifications use the chart scanner and closed candles only."""
from datetime import datetime, timezone
from decimal import Decimal

import logging

import bot_store
import market_service
import messages
from assets import short_name
from config import TIMEFRAMES
from strategy import btc_size, btc_worth_cost
from learn.telegram import Refused
from market_structure import market_structure

log = logging.getLogger("alert_bot")


def scan(frame):
    closed = frame.loc[frame["closed"]].tail(180)
    # Keep UTC identities for deduplication even when chart labels use exchange time.
    times = [int(bot_store.utc(t).timestamp()) for t in closed.index]
    bars = market_service.chart_candles(closed, times)
    return bars, market_structure(bars, closed["closed"], event_limit=360)


def targets(entry, target):
    # Match app/utils/chartTargets.ts including rounding at half cents.
    seen = {entry, target}
    for stage, fraction in enumerate((.5, .75), 1):
        price = float(Decimal.from_float(entry + (target - entry) * fraction).quantize(Decimal("0.01")))
        if price not in seen:
            yield stage, price
            seen.add(price)
    yield 3, target


def candle_time(timestamp):
    when = datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"🕒 {when}"


def header(bot, tf, side):
    return f"FVG {side} · {short_name(bot.market)} ({tf})"


def notify(bot, state, send, fresh):
    """Only a new retest on the most recently closed bar can become an entry."""
    if not state or not fresh:
        return
    km = bot.language == "km"
    plan, gap = state["plan"], state["gap"]
    if not plan:
        if gap and bot.send_status:
            key = f"{bot.market}_{bot.timeframe}_fvg_setup"
            identity = str(gap["time"])
            with bot_store.connect() as conn:
                row = conn.execute("SELECT value FROM sent_alerts WHERE key=%s", (key,)).fetchone()
                if row and row[0] == identity:
                    return
                side = "BUY" if gap["up"] else "SELL"
                title = "រង់ចាំការសាកល្បងឡើងវិញ" if km else "WAIT · setup only, awaiting retest"
                send(f"👀 {header(bot, bot.timeframe, side)}\n⏳ {title}\n\n"
                     f"📍 FVG: {gap['low']:.2f} – {gap['high']:.2f}\n{candle_time(state['asOf'])}")
                conn.execute("""INSERT INTO sent_alerts (key,value) VALUES (%s,%s)
                                ON CONFLICT (key) DO UPDATE SET value=excluded.value""", (key, identity))
        return
    if plan["time"] != state["asOf"]:
        return
    if bot.market == "BTCUSD" and not btc_worth_cost(plan["entry"], plan["stop"], plan["target"], bot.btc_cost):
        reason = "the stop is too close for the costs"
    else:
        reason = bot_store.entry_block(bot, plan["side"])
    if reason:
        log.info("%s: new FVG signal not sent, %s", bot.market, reason)
        return
    title = "បញ្ជាក់ការសាកល្បងឡើងវិញ" if km else "Retest confirmed"
    entry = "តម្លៃចូល" if km else "Entry"
    guide = "កម្រិតយោង" if km else "guide"
    final = "TP ចុងក្រោយ" if km else "Final TP"
    icon = "🟢" if plan["side"] == "BUY" else "🔴"
    lines = [f"{icon} {header(bot, bot.timeframe, plan['side'])}", f"✅ {title}", "",
             f"📍 {entry}: {plan['entry']:.2f}", f"🛑 SL: {plan['stop']:.2f}"]
    for stage, price in targets(plan["entry"], plan["target"]):
        label = final if stage == 3 else f"TP{stage} ({guide})"
        lines.append(f"{'🎯' if stage == 3 else '▫️'} {label}: {price:.2f}")
    risk, cost = bot.risk_usd, None
    if bot.market == "BTCUSD":
        cost = bot.btc_cost
        quantity, risk = btc_size(risk, plan["entry"], plan["stop"], cost, bot.btc_profile)
        if not quantity:
            return
        lines.extend([f"📦 {bot.size_text(quantity)}", messages.btc_cost_line(cost, km)])
    lines.extend(["", messages.risk_line(risk, km), candle_time(plan["time"])])
    if bot_store.reserve_fvg(bot, plan, risk, cost):
        try:
            send("\n".join(lines))
        except Refused:
            bot_store.release_fvg(bot, plan)
            raise


def milestones(bars, state, timestamp, entry, stop, target, stage):
    """Replay later bars only. On an ambiguous candle use the stop first."""
    if not bars or timestamp < bars[0]["time"]:
        yield 3, "EXPIRED", None, None
        return
    breaks = {event["end"] for event in state["events"] if event["name"] != "Liquidity sweep"}
    buy = target > entry
    for bar in bars:
        t = bar["time"]
        if t <= timestamp:
            continue
        if (bar["low"] <= stop if buy else bar["high"] >= stop):
            fill = (min if buy else max)(bar["open"], stop)
            yield 3, "SL", fill, t
            return
        for step, price in targets(entry, target):
            if step > stage and (bar["high"] >= price if buy else bar["low"] <= price):
                yield step, "Final TP" if step == 3 else f"TP{step}", price, t
                stage = step
                if step == 3:
                    return
        if t in breaks:
            yield 3, "INVALIDATED", None, t
            return


def results(bot, row, snapshot, send, cutoff):
    tf, timestamp, entry, stop, target, stage, risk, cost = row
    bars, state = snapshot
    if not state:
        return
    side = "BUY" if target > entry else "SELL"
    for step, name, price, time in milestones(bars, state, timestamp, entry, stop, target, stage):
        ended = ()
        if step == 3:
            fill = price
            if name == "INVALIDATED":       # no order fills here: estimate an exit at that close
                fill = next(bar["close"] for bar in bars if bar["time"] == time)
            net = None
            if fill is not None:
                move = (fill - entry) * (1 if side == "BUY" else -1)
                net = (move - (cost or 0)) / (abs(entry - stop) + (cost or 0))
            ended = ("TP" if name == "Final TP" else name, net,
                     None if time is None else time + TIMEFRAMES[tf]["candle"].total_seconds())
        if not bot_store.set_fvg_stage(bot.market, tf, timestamp, stage, step, *ended):
            return
        if bot.send_exits and time is not None and time >= cutoff:
            km = bot.language == "km"
            label = "សញ្ញាអស់សុពលភាព" if km else "Setup invalidated"
            if price is not None:
                verb = "បានប៉ះ" if km else "reached"
                label = f"{name} {verb} · {price:.2f}"
            if risk is not None and price is not None:
                # TP1 and TP2 are price guides, not partial fills.
                base = Decimal(str(entry))
                multiple = (Decimal(str(price)) - base) / (base - Decimal(str(stop)))
                basis = "គិតលើទំហំទាំងមូល មុនថ្លៃសេវា" if km else "Full position, before costs"
                if cost is not None:
                    fee = Decimal(str(cost))
                    move = (Decimal(str(price)) - base) * (1 if side == "BUY" else -1)
                    multiple = (move - fee) / (abs(base - Decimal(str(stop))) + fee)
                    basis = "គិតលើទំហំទាំងមូល ក្រោយថ្លៃសេវាប៉ាន់ស្មាន" if km else "Full position, after estimated costs"
                estimate = messages.estimated_result(risk, multiple, km)
                label += f"\n{estimate}\n{basis}"
            try:
                icon = {"SL": "🛑", "INVALIDATED": "⚠️", "Final TP": "✅"}.get(name, "🎯")
                send(f"{icon} {label}\n{header(bot, tf, side)}\n\n📍 {'តម្លៃចូល' if km else 'Entry'}: {entry:.2f}\n"
                     f"{candle_time(time)}")
            except Refused:
                bot_store.set_fvg_stage(bot.market, tf, timestamp, step, stage)
                raise
        stage = step
