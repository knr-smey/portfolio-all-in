"""
messages.py - The text of every Telegram alert, in Khmer ("km") and English ("en").

The language is chosen per bot in the dashboard (/admin -> Trade).

To change a sentence, just edit the text below. Trading words (BUY, SELL, SL,
TP, EMA, RSI) are kept in English in brackets because brokers and TradingView
use them.
"""
from decimal import Decimal, ROUND_HALF_UP

from assets import short_name
from strategy import SIGNAL_NAMES

TREND_KM = {"UP": "ឡើង", "DOWN": "ចុះ", "FLAT": "មិនច្បាស់"}


def dollars(value, signed=False):
    amount = Decimal(str(value))
    sign = "-" if amount < 0 else "+" if signed and amount > 0 else ""
    rounded = abs(amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if amount and abs(amount) < Decimal("0.01"):
        return f"{sign}< $0.01"
    return f"{sign}${rounded:,.2f}"


def targets(entry, target):
    # Match app/utils/chartTargets.ts including rounding at half cents.
    seen = {entry, target}
    for stage, fraction in enumerate((.5, .75), 1):
        price = float(Decimal.from_float(entry + (target - entry) * fraction).quantize(Decimal("0.01")))
        if price not in seen:
            yield stage, price
            seen.add(price)
    yield 3, target


def btc_entry(side, timeframe, entry, stop, target, lang):
    """TP1 and TP2 are chart guides. Only TP3 is the strategy target."""
    icon = "🟢" if side == "BUY" else "🔴"
    label = "តម្លៃចូល" if lang == "km" else "Entry"
    lines = [f"{icon} BTC {side} · {timeframe}", "", f"📍 {label}: {entry:.2f}", f"🛑 SL: {stop:.2f}", ""]
    lines.extend(f"🎯 TP{stage}: {price:.2f}" for stage, price in targets(entry, target))
    return "\n".join(lines)


def risk_line(risk, km):
    return f"📊 {'ហានិភ័យ' if km else 'Risk'} (1R): {dollars(risk)}"


def estimated_result(risk, multiple, km):
    amount = risk * Decimal(str(multiple))
    label = "ចំណេញ/ខាតប៉ាន់ស្មាន" if km else "Estimated P&L"
    return f"💰 {label}: {dollars(amount, signed=True)}"


def _side_name(side) -> str:
    """Accept 1 / -1 or "BUY" / "SELL" and return "BUY" / "SELL"."""
    return side if isinstance(side, str) else SIGNAL_NAMES[side]


# ---------------------------------------------------------------------------
# Bot started / test message
# ---------------------------------------------------------------------------
def started(timeframe: str, lang: str, name: str = "GOLD") -> str:
    if lang == "km":
        return f"🤖 Bot ជូនដំណឹង {name} បានចាប់ផ្តើមហើយ (timeframe {timeframe})"
    return f"{name} alert bot started (timeframe {timeframe})"


def test_message(lang: str) -> str:
    if lang == "km":
        return "✅ សារសាកល្បងពីគេហទំព័រ Gold Terminal – Telegram ដំណើរការល្អ!"
    return "✅ Test message from your Gold Terminal website"


# ---------------------------------------------------------------------------
# A new trade was opened
# ---------------------------------------------------------------------------
def entry(trade: dict, candle, timeframe: str, lang: str, name: str = "GOLD") -> str:
    side = _side_name(trade["side"])
    if name == "BTC" or trade.get("btc_cost") is not None:
        return btc_entry(side, timeframe, trade["entry"], trade["sl"], trade["tp"], lang)
    buy = side == "BUY"
    icon = "🟢" if buy else "🔴"
    km = lang == "km"
    action = "ទិញ" if buy else "លក់"
    title = f"{action} ({side} {name})" if km else f"{side} {name}"
    risk = risk_line(trade["risk_usd"], km) + "\n" if "risk_usd" in trade else ""
    lots = f"{trade['lots']:.2f}" if trade["lots"] > 0 else "< 0.01"
    trend = candle["trend"]
    trend_icon = {"UP": "📈", "DOWN": "📉"}.get(trend, "↔️")
    return (
        f"{icon} {title} ({timeframe}) · EMA\n\n"
        f"📍 {'តម្លៃចូល (Entry)' if km else 'Entry'}: {trade['entry']:.2f}\n"
        f"🛑 {'កាត់ខាត (SL)' if km else 'SL'}: {trade['sl']:.2f}\n"
        f"🎯 {'យកចំណេញ (TP)' if km else 'TP'}: {trade['tp']:.2f}\n"
        f"{risk}"
        f"📦 {'ទំហំ' if km else 'Size'}: {lots}\n\n"
        f"{trend_icon} {'និន្នាការ' if km else 'Trend'}: {TREND_KM.get(trend, trend) if km else trend}"
        f"  ·  RSI: {candle['rsi']:.1f}\n"
        f"🕒 {'ពេលទៀន' if km else 'Candle'}: {candle.name:%Y-%m-%d %H:%M}"
    )


# ---------------------------------------------------------------------------
# A trade was closed: TP hit, SL hit, or early exit (stop buying / selling)
# ---------------------------------------------------------------------------
def exit_(trade, timeframe: str, lang: str, name: str = "GOLD", risk_usd: Decimal | None = None) -> str:
    side = _side_name(trade["side"])
    buy = side == "BUY"
    reason = trade["reason"]
    km = lang == "km"
    if reason == "TP":
        title = "✅ ដល់គោលដៅចំណេញ (TP HIT)" if km else "✅ TP HIT"
    elif reason == "SL":
        title = "🛑 ប៉ះកម្រិតកាត់ខាត (SL HIT)" if km else "🛑 SL HIT"
    else:
        title = "⚠️ ចេញមុន (EXIT)" if km else "⚠️ EARLY EXIT"
    heading = f"{title}\n{side} {name} ({timeframe}) · EMA"
    if reason not in ("TP", "SL"):
        if km:
            cross = "កាត់ចុះក្រោម" if buy else "កាត់ឡើងលើ"
            heading += f"\nEMA 9 {cross} EMA 21 វិញ"
        else:
            heading += f"\nEMA 9 crossed back {'below' if buy else 'above'} EMA 21"
    result = trade["result_r"]
    money = ""
    if risk_usd is not None:
        money = f"{estimated_result(risk_usd, result, km)}\n{risk_line(risk_usd, km)}\n"
    elif trade.get("lots", 0) > 0 and "pnl_usd" in trade and "risk_usd" in trade:
        amount = trade["pnl_usd"]
        sign = "+" if amount > 0 else "-" if amount < 0 else ""
        money = (
            f"💰 {'ចំណេញ/ខាតប៉ាន់ស្មាន' if km else 'Estimated P&L'}: {sign}${abs(amount):,.2f}\n"
            f"📊 {'ហានិភ័យ' if km else 'Risk'} (1R): ${trade['risk_usd']:,.2f} · {trade['lots']:.2f} lots\n"
        )
    return (
        f"{heading}\n\n"
        f"{money}"
        f"{'លទ្ធផល' if km else 'Result'}: {result:+.2f}R\n\n"
        f"📍 {'តម្លៃចូល (Entry)' if km else 'Entry'}: {trade['entry']:.2f}\n"
        f"🏁 {'តម្លៃចេញ (Exit)' if km else 'Exit'}: {trade['exit']:.2f}\n"
        f"🕒 {'ពេលទៀន' if km else 'Candle'}: {trade['exit_date']:%Y-%m-%d %H:%M}"
    )


# ---------------------------------------------------------------------------
# "What to do now" when there is no trade to join
# ---------------------------------------------------------------------------
def _status_km(st: dict, s) -> tuple:
    """Khmer title and lines for each status code (see strategy.market_status)."""
    rsi = st["rsi"]
    far = abs(st["stretch"])
    buy_rsi = f"{s.buy_rsi_min:.0f}–{s.buy_rsi_max:.0f}"
    sell_rsi = f"{s.sell_rsi_min:.0f}–{s.sell_rsi_max:.0f}"
    code = st["code"]

    if code == "WAIT_UP":
        lines = ["កុំទាន់ចូលពេលនេះ", "តម្លៃឡើងទៅហើយ – ហួសចំណុចចូលល្អ"]
        if far > 1.5:
            lines.append(f"តម្លៃនៅឆ្ងាយពី EMA 21 ចំនួន {far:.1f} ATR – ឆ្ងាយពេក កុំដេញតាម")
        lines.append("ចាំ EMA 9 កាត់ឡើងលើ EMA 21 ម្ដងទៀត សឹមទិញ")
        return "⏸ មិនទាន់មានសញ្ញា – រង់ចាំសិន (WAIT)", lines
    if code == "WAIT_DOWN":
        lines = ["កុំទាន់ចូលពេលនេះ", "តម្លៃចុះទៅហើយ – ហួសចំណុចចូលល្អ"]
        if far > 1.5:
            lines.append(f"តម្លៃនៅឆ្ងាយពី EMA 21 ចំនួន {far:.1f} ATR – ឆ្ងាយពេក កុំដេញតាម")
        lines.append("ចាំ EMA 9 កាត់ចុះក្រោម EMA 21 ម្ដងទៀត សឹមលក់")
        return "⏸ មិនទាន់មានសញ្ញា – រង់ចាំសិន (WAIT)", lines
    if code == "SETUP_BUY":
        return "👀 ជិតមានសញ្ញាទិញ (BUY SETUP)", [
            "និន្នាការឡើង ប៉ុន្តែតម្លៃកំពុងចុះមកវិញបន្តិច",
            "ទិញ ពេល EMA 9 កាត់ឡើងលើ EMA 21",
            f"ហើយ RSI នៅចន្លោះ {buy_rsi} (ឥឡូវ {rsi:.0f})"]
    if code == "SETUP_SELL":
        return "👀 ជិតមានសញ្ញាលក់ (SELL SETUP)", [
            "និន្នាការចុះ ប៉ុន្តែតម្លៃកំពុងងើបឡើងវិញបន្តិច",
            "លក់ ពេល EMA 9 កាត់ចុះក្រោម EMA 21",
            f"ហើយ RSI នៅចន្លោះ {sell_rsi} (ឥឡូវ {rsi:.0f})"]
    if code == "SKIP_BUY":
        return "🚫 រំលងសញ្ញាទិញ (BUY SKIPPED)", [
            "EMA 9 បានកាត់ឡើងលើ EMA 21",
            f"ប៉ុន្តែ RSI {rsi:.0f} នៅក្រៅចន្លោះ {buy_rsi}",
            "កុំចូល – ចាំ EMA កាត់គ្នាលើកក្រោយ"]
    if code == "SKIP_SELL":
        return "🚫 រំលងសញ្ញាលក់ (SELL SKIPPED)", [
            "EMA 9 បានកាត់ចុះក្រោម EMA 21",
            f"ប៉ុន្តែ RSI {rsi:.0f} នៅក្រៅចន្លោះ {sell_rsi}",
            "កុំចូល – ចាំ EMA កាត់គ្នាលើកក្រោយ"]
    if code == "NO_TREND":
        return "💤 និន្នាការមិនច្បាស់ – កុំទាន់ចូល (NO TREND)", [
            "តម្លៃ និង EMA 50 មិនទាន់នៅខាងដូចគ្នានៃ EMA 200",
            "ចាំឱ្យនិន្នាការច្បាស់សិន"]
    if code == "HOLD_BUY":
        return "🟢 រក្សាការទិញ (HOLD BUY)", ["ការជួញដូរកំពុងបើក", "ទុក SL និង TP នៅដដែល"]
    return "🔴 រក្សាការលក់ (HOLD SELL)", ["ការជួញដូរកំពុងបើក", "ទុក SL និង TP នៅដដែល"]


def status(st: dict, candle, timeframe: str, settings, lang: str, name: str | None = None) -> str:
    name = name or short_name(settings.symbol)
    if lang == "km":
        title, lines = _status_km(st, settings)
        trend = TREND_KM.get(candle["trend"], candle["trend"])
        return (
            f"{title} · {name} ({timeframe}) · EMA\n\n• " + "\n• ".join(lines) + "\n\n"
            f"💵 តម្លៃ: {candle['Close']:.2f} · និន្នាការ {trend} · RSI {candle['rsi']:.0f}\n"
            f"🕒 ពេលទៀន (Candle): {candle.name:%Y-%m-%d %H:%M}"
        )
    return (
        f"{st['icon']} {st['title']} · {name} ({timeframe}) · EMA\n\n• " + "\n• ".join(st["lines"]) + "\n\n"
        f"💵 Price: {candle['Close']:.2f} · Trend {candle['trend']} · RSI {candle['rsi']:.0f}\n"
        f"🕒 Candle: {candle.name:%Y-%m-%d %H:%M}"
    )
