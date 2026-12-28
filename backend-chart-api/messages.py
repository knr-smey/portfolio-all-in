"""
messages.py - The text of every Telegram alert, in Khmer ("km") and English ("en").

Choose the language in your .env file:
    ALERT_LANGUAGE=km     (Khmer)
    ALERT_LANGUAGE=en     (English)

To change a sentence, just edit the text below. Trading words (BUY, SELL, SL,
TP, EMA, RSI) are kept in English in brackets because brokers and TradingView
use them.
"""
from assets import short_name
from strategy import SIGNAL_NAMES

TREND_KM = {"UP": "ឡើង", "DOWN": "ចុះ", "FLAT": "មិនច្បាស់"}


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
    buy = side == "BUY"
    icon = "🟢" if buy else "🔴"
    if lang == "km":
        title = f"{icon} {'ទិញ' if buy else 'លក់'} {name} ({side} {name}) ({timeframe})"
        return (
            f"{title}\n"
            f"តម្លៃចូល (Entry): {trade['entry']:.2f}\n"
            f"ឈប់ខាត (SL): {trade['sl']:.2f}\n"
            f"យកចំណេញ (TP): {trade['tp']:.2f}\n"
            f"ទំហំ (Lots): {trade['lots']:.2f}\n"
            f"និន្នាការ (Trend): {TREND_KM.get(candle['trend'], candle['trend'])}\n"
            f"RSI: {candle['rsi']:.1f}\n"
            f"ពេលទៀន (Candle): {candle.name:%Y-%m-%d %H:%M}"
        )
    return (
        f"{icon} {side} {name} ({timeframe})\n"
        f"Entry: {trade['entry']:.2f}\n"
        f"SL: {trade['sl']:.2f}\n"
        f"TP: {trade['tp']:.2f}\n"
        f"Lots: {trade['lots']:.2f}\n"
        f"Trend: {candle['trend']}\n"
        f"RSI: {candle['rsi']:.1f}\n"
        f"Candle: {candle.name:%Y-%m-%d %H:%M}"
    )


# ---------------------------------------------------------------------------
# A trade was closed: TP hit, SL hit, or early exit (stop buying / selling)
# ---------------------------------------------------------------------------
def exit_(trade, timeframe: str, lang: str, name: str = "GOLD") -> str:
    side = _side_name(trade["side"])
    buy = side == "BUY"
    reason = trade["reason"]
    if lang == "km":
        side_km = "ការទិញ" if buy else "ការលក់"
        if reason == "TP":
            title = f"✅ ដល់គោលដៅចំណេញ (TP HIT) – {side_km} ({side} {name}) ({timeframe})"
        elif reason == "SL":
            title = f"❌ ប៉ះឈប់ខាត (SL HIT) – {side_km} ({side} {name}) ({timeframe})"
        else:
            stop = "ឈប់ទិញ" if buy else "ឈប់លក់"
            cross = "EMA 9 កាត់ចុះក្រោម EMA 21 វិញ" if buy else "EMA 9 កាត់ឡើងលើ EMA 21 វិញ"
            title = f"⚠️ ចេញពី{side_km} (EXIT {side} {name}) – {stop} ({timeframe})\n{cross}"
        return (
            f"{title}\n"
            f"តម្លៃចូល (Entry): {trade['entry']:.2f}\n"
            f"តម្លៃចេញ (Exit): {trade['exit']:.2f}\n"
            f"លទ្ធផល (Result): {trade['result_r']:+.2f}R\n"
            f"ពេលទៀន (Candle): {trade['exit_date']:%Y-%m-%d %H:%M}"
        )
    if reason == "TP":
        title = f"✅ TP HIT - {side} {name} ({timeframe})"
    elif reason == "SL":
        title = f"❌ SL HIT - {side} {name} ({timeframe})"
    else:
        action = "Stop buying" if buy else "Stop selling"
        cross = "below" if buy else "above"
        title = f"⚠️ EXIT {side} {name} - {action} ({timeframe})\nEMA 9 crossed back {cross} EMA 21"
    return (
        f"{title}\n"
        f"Entry: {trade['entry']:.2f}\n"
        f"Exit: {trade['exit']:.2f}\n"
        f"Result: {trade['result_r']:+.2f}R\n"
        f"Candle: {trade['exit_date']:%Y-%m-%d %H:%M}"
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
        lines = ["កុំចូលពេលនេះ", "តម្លៃឡើងរួចហើយ – ខកខានចំណុចចូល"]
        if far > 1.5:
            lines.append(f"តម្លៃឆ្ងាយពី EMA 21 ដល់ {far:.1f} ATR – ឆ្ងាយពេក កុំដេញ")
        lines.append("រង់ចាំ EMA 9 កាត់ឡើងលើ EMA 21 ថ្មីម្តងទៀត ទើបទិញ")
        return "⏸ គ្មានសញ្ញា – រង់ចាំ (NO SIGNAL – WAIT)", lines
    if code == "WAIT_DOWN":
        lines = ["កុំចូលពេលនេះ", "តម្លៃចុះរួចហើយ – ខកខានចំណុចចូល"]
        if far > 1.5:
            lines.append(f"តម្លៃឆ្ងាយពី EMA 21 ដល់ {far:.1f} ATR – ឆ្ងាយពេក កុំដេញ")
        lines.append("រង់ចាំ EMA 9 កាត់ចុះក្រោម EMA 21 ថ្មីម្តងទៀត ទើបលក់")
        return "⏸ គ្មានសញ្ញា – រង់ចាំ (NO SIGNAL – WAIT)", lines
    if code == "SETUP_BUY":
        return "👀 កំពុងរៀបចំសញ្ញាទិញ (BUY SETUP)", [
            "និន្នាការឡើង តម្លៃកំពុងស្រុតចុះបន្តិច",
            "ទិញនៅពេល EMA 9 កាត់ឡើងលើ EMA 21",
            f"ហើយ RSI នៅចន្លោះ {buy_rsi} (ឥឡូវ {rsi:.0f})"]
    if code == "SETUP_SELL":
        return "👀 កំពុងរៀបចំសញ្ញាលក់ (SELL SETUP)", [
            "និន្នាការចុះ តម្លៃកំពុងងើបឡើងបន្តិច",
            "លក់នៅពេល EMA 9 កាត់ចុះក្រោម EMA 21",
            f"ហើយ RSI នៅចន្លោះ {sell_rsi} (ឥឡូវ {rsi:.0f})"]
    if code == "SKIP_BUY":
        return "🚫 រំលងសញ្ញាទិញ (BUY SKIPPED)", [
            "EMA 9 បានកាត់ឡើងលើ EMA 21",
            f"ប៉ុន្តែ RSI {rsi:.0f} នៅក្រៅចន្លោះ {buy_rsi}",
            "កុំចូល – រង់ចាំការកាត់លើកក្រោយ"]
    if code == "SKIP_SELL":
        return "🚫 រំលងសញ្ញាលក់ (SELL SKIPPED)", [
            "EMA 9 បានកាត់ចុះក្រោម EMA 21",
            f"ប៉ុន្តែ RSI {rsi:.0f} នៅក្រៅចន្លោះ {sell_rsi}",
            "កុំចូល – រង់ចាំការកាត់លើកក្រោយ"]
    if code == "NO_TREND":
        return "💤 គ្មាននិន្នាការ – នៅក្រៅទីផ្សារ (NO TREND)", [
            "និន្នាការមិនទាន់ច្បាស់លាស់",
            "រង់ចាំរហូតដល់មាននិន្នាការច្បាស់"]
    if code == "HOLD_BUY":
        return "🟢 កាន់ការទិញ (HOLD BUY)", ["មានការជួញដូរកំពុងបើក", "ទុក SL និង TP ដដែល"]
    return "🔴 កាន់ការលក់ (HOLD SELL)", ["មានការជួញដូរកំពុងបើក", "ទុក SL និង TP ដដែល"]


def status(st: dict, candle, timeframe: str, settings, lang: str, name: str | None = None) -> str:
    name = name or short_name(settings.symbol)
    if lang == "km":
        title, lines = _status_km(st, settings)
        trend = TREND_KM.get(candle["trend"], candle["trend"])
        return (
            f"{title} – {name} ({timeframe})\n" + "\n".join(lines) + "\n\n"
            f"តម្លៃ: {candle['Close']:.2f} · និន្នាការ {trend} · RSI {candle['rsi']:.0f}\n"
            f"ពេលទៀន (Candle): {candle.name:%Y-%m-%d %H:%M}"
        )
    return (
        f"{st['icon']} {st['title']} – {name} ({timeframe})\n" + "\n".join(st["lines"]) + "\n\n"
        f"Price: {candle['Close']:.2f} · Trend {candle['trend']} · RSI {candle['rsi']:.0f}\n"
        f"Candle: {candle.name:%Y-%m-%d %H:%M}"
    )
