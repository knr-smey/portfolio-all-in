"""messages.py - The text of the Telegram messages. Words are in locales/<language>.json."""
import json
from pathlib import Path

from learn.engine import Close, Trade
from learn.markets import Market

_FOLDER = Path(__file__).with_name("locales")


def words(language: str = "en") -> dict:
    return json.loads((_FOLDER / f"{language}.json").read_text())


def message(kind: str, market: Market, trade: Trade, closed: Close | None, *, late=False, replay=False, language="en") -> str:
    w = words(language)

    def price(value: float) -> str:
        return f"{value:,.{market.decimals}f}"

    is_close = kind == "close"
    lines = [
        w["closeTitle"][closed.outcome] if is_close else w["openTitle"],
        *([w["replay"]] if replay else []),
        "",
        f"{w['market']}: {market.symbol}",
        f"{w['timeframe']}: {market.timeframe.upper()}",
        f"{w['entry']}: {price(trade.entry)}",
        f"{w['stop']}: {price(trade.stop)}",
        f"{w['target']}: {price(trade.target)}",
    ]
    if is_close:
        lines += [f"{w['exit']}: {price(closed.exit)}", f"{w['reason']}: {w['outcome'][closed.outcome]}",
                  f"{w['result']}: {closed.return_pct:+.2f}% {w['afterCosts']}"]
    else:
        lines += [f"{w['reason']}: {trade.reason}", f"{w['result']}: {w['resultOpen']}"]
    when = closed.exit_time if is_close else trade.entry_time
    lines.append(f"{w['candle']}: {when:%Y-%m-%d %H:%M} UTC")
    if late:
        lines.append(w["late"])
    return "\n".join([*lines, "", w["warning"]])
