"""Closed-candle ICT paper and Telegram execution. No exchange orders."""
from decimal import Decimal

from psycopg.types.json import Jsonb

import bot_store
import config
import messages
from db import connect
from ict import outcome, setups
from learn.telegram import Refused
from strategy import btc_size

# Reuse one evaluation per closed candle and settings across minute polls.
_last = None


def candidate(frame, minutes, cost, filters):
    global _last
    key = (frame.index[-1], minutes, cost, tuple(filters))
    if _last is None or _last[0] != key:
        plan = next((plan for i, plan in setups(frame, minutes, cost, filters) if i == len(frame)-1), None)
        _last = key, plan
    return _last[1]


def snapshot(bot, mode, time, label):
    with connect() as conn:
        count, pnl = conn.execute(
            """SELECT count(*), coalesce(sum(pnl),0) FROM ict_signals
               WHERE market=%s AND mode=%s AND timeframe=%s AND pnl IS NOT NULL""",
            (bot.market, mode, bot.timeframe)).fetchone()
        last = conn.execute(
            """SELECT result, pnl FROM ict_signals WHERE market=%s AND mode=%s AND timeframe=%s
               AND result IS NOT NULL ORDER BY entry_time DESC LIMIT 1""",
            (bot.market, mode, bot.timeframe)).fetchone()
        summary = f"All settings · {count} closed · {messages.dollars(pnl, signed=True)}"
        if last:
            summary += f" · Last {last[0]}"
            if last[1] is not None:
                summary += " " + messages.dollars(last[1], signed=True)
        status = dict(time=time, timeframe=bot.timeframe, mode=mode, label=label, summary=summary)
        conn.execute("""UPDATE public.signal_bots SET ict_status=%s
                        WHERE market=%s AND ict_status IS DISTINCT FROM %s""",
                     (Jsonb(status), bot.market, Jsonb(status)))


def settle(bot, mode, get_frame, send, now):
    with connect() as conn:
        row = conn.execute("""SELECT timeframe, entry_time, plan FROM ict_signals
                              WHERE market=%s AND mode=%s AND result IS NULL""",
                           (bot.market, mode)).fetchone()
    if not row:
        return None
    tf, timestamp, plan = row
    df = get_frame(tf)
    df = df.loc[df.closed]
    step = int(tf[:-1]) * 60
    times = [int(t.timestamp()) for t in df.index]
    bars = zip(times, df.Open, df.High, df.Low)
    exit_info = None
    previous = timestamp
    for t, o, h, l in bars:
        if t <= timestamp:
            continue
        if t != previous + step:
            exit_info = (t, "EXPIRED", None)
            break
        previous = t
        exit_info = outcome(plan, [(t, o, h, l)])
        if exit_info:
            break
    if not exit_info:
        return f"OPEN · {tf} · {describe(plan)}"
    t, reason, fill = exit_info
    pnl = None
    if fill is not None:
        move = (Decimal(str(fill)) - Decimal(str(plan["entry"]))) * (1 if plan["side"] == "BUY" else -1)
        pnl = (move - Decimal(str(plan["cost"]))) * Decimal(plan["quantity"])
    key = (bot.market, mode, tf, timestamp)
    with connect() as conn:
        if not conn.execute("""UPDATE ict_signals SET result=%s,pnl=%s WHERE market=%s AND mode=%s
                               AND timeframe=%s AND entry_time=%s AND result IS NULL""",
                            (reason, pnl, *key)).rowcount:
            return "WAIT"
    if send and bot.send_exits and 0 <= now.timestamp() - t - step < 172800:
        text = f"ICT · BTC {tf} · {plan['side']} · {reason}"
        if pnl is not None:
            label = "ចំណេញ/ខាតប៉ាន់ស្មាន" if bot.language == "km" else "Estimated P&L"
            text += f"\n📍 {plan['entry']:.2f} → {fill:.2f}\n💰 {label} · {messages.dollars(pnl, signed=True)}"
        try:
            send(text)
        except Refused:
            with connect() as conn:
                conn.execute("""UPDATE ict_signals SET result=NULL,pnl=NULL WHERE market=%s AND mode=%s
                                AND timeframe=%s AND entry_time=%s""", key)
            raise
    return None


def describe(plan):
    return (f"{plan['side']} {plan['score']}/100 · {plan['entry']:.2f} · "
            f"SL {plan['stop']:.2f} · TP {plan['target']:.2f}")


def check(bot, get_frame, send, clock, fresh):
    if bot.market != "BTCUSD":
        return
    mode = "telegram" if send else "paper"
    settings = bot.ict or {}
    active = settle(bot, mode, get_frame, send, clock())
    if bot.strategy != "ict" or settings.get("mode") != mode or bot.timeframe not in ("5m", "15m"):
        return
    tf = bot.timeframe
    df = get_frame(tf)
    df = df.loc[df.closed]
    if df.empty:
        return
    last = df.index[-1]
    timestamp = int(last.timestamp())

    def status(label):
        snapshot(bot, mode, timestamp, label)

    if active:
        return status(active)
    if not fresh(tf, last, clock()):
        return status("WAIT · delayed candles")
    minutes = int(tf[:-1])
    if len(df) < 21 * 240 // minutes + 240 // minutes:
        return status("WAIT · building 4h history")
    cost = bot.btc_cost + config.ICT_SLIPPAGE
    plan = candidate(df, minutes, cost, settings["filters"])
    if not plan:
        return status("WAIT · no confirmed retest")
    if not plan["eligible"] or plan["score"] < settings["score"]:
        return status(f"WAIT · {plan['score']}/100 · net {plan['rr']}R")
    quantity, risk = btc_size(bot.risk_usd, plan["entry"], plan["stop"], cost, bot.btc_profile)
    if not quantity:
        return status("WAIT · below minimum size for this account")
    if send and bot_store.sent_today(bot.market) >= bot.daily_limit:
        return status("WAIT · daily limit")
    if not fresh(tf, last, clock()):
        return status("WAIT · delayed candles")
    plan = dict(plan, quantity=str(quantity), cost=cost)
    key = (bot.market, mode, tf, timestamp)
    with connect() as conn:
        inserted = conn.execute("""INSERT INTO ict_signals(market,mode,timeframe,entry_time,plan)
                                   VALUES(%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""", (*key, Jsonb(plan)))
        if not inserted.rowcount:
            return
    if send:
        km = bot.language == "km"
        title = "ពិន្ទុបញ្ជាក់" if km else "Confirmation score"
        entry = "តម្លៃចូល" if km else "Entry"
        icon = "🟢" if plan["side"] == "BUY" else "🔴"
        try:
            send(f"{icon} BTC {tf} · ICT + SMC · {plan['side']}\n"
                 f"{title} · {plan['score']}/100 · {plan['structure']}\n"
                 f"{', '.join(plan['passed'])}\n📍 {entry} {plan['entry']:.2f}\n"
                 f"🛑 SL {plan['stop']:.2f}\n🎯 TP {plan['target']:.2f} · {plan['rr']}R\n"
                 f"📦 {bot.size_text(quantity)}\n{messages.risk_line(risk, km)}\n"
                 f"{messages.btc_cost_line(cost, km)}\n🕒 {last:%Y-%m-%d %H:%M} UTC")
        except Refused:
            with connect() as conn:
                conn.execute("""DELETE FROM ict_signals WHERE market=%s AND mode=%s
                                AND timeframe=%s AND entry_time=%s""", key)
            raise
    status("OPEN · " + describe(plan))
