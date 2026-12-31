"""
backtest.py - Replays the strategy on past candles and writes the result for the website.

    python -m learn.backtest btc-usdt                      # print the result
    python -m learn.backtest btc-usdt --out result.json    # also write the website's file

Each trade uses the whole balance (no borrowed money), so it compares fairly with
buy-and-hold: buying once at the start, with the same costs, and keeping it.
"""
import argparse
import json
import math
from dataclasses import dataclass

import pandas as pd

from learn.adapters import load_candles
from learn.engine import Close, Trade, add_signals, buy_price, check_close, net_return, open_trade, sell_price
from learn.hours import nights
from learn.markets import Market, load_markets

WARM_UP = 200   # candles before the first trade, so the averages have settled
FIRST_DAY = "2017-08-17"


@dataclass
class Result:
    trades: list[tuple[Trade, Close]]
    open_trade: Trade | None
    equity: pd.Series       # strategy, 1 = the money at the start
    hold: pd.Series         # buy-and-hold


def run(candles: pd.DataFrame, market: Market) -> Result:
    df = add_signals(candles[candles["closed"]], market)
    rows = df.to_dict("records")
    times = list(df.index)
    if len(rows) <= WARM_UP + 1:
        raise ValueError("Not enough candles for a backtest")

    trades, trade, balance, signal = [], None, 1.0, None
    equity, hold = [], []
    first = buy_price(market, rows[WARM_UP]["Open"])
    for i in range(WARM_UP, len(rows)):
        row, now = rows[i], times[i]
        if trade is None and signal is not None:
            trade = open_trade(market, times[i - 1], signal, now, row["Open"])
        if trade is not None:
            closed = check_close(market, trade, now, row)
            if closed:
                balance *= 1 + closed.return_pct / 100
                trades.append((trade, closed))
                trade = None
        value = balance
        if trade is not None:   # what the open trade would give if sold now
            value *= 1 + net_return(market, trade.entry, sell_price(market, row["Close"]), nights(market.hours, trade.entry_time, now))
        equity.append(value)
        hold.append(1 + net_return(market, first, sell_price(market, row["Close"]), nights(market.hours, times[WARM_UP], now)))
        signal = row if trade is None and row["signal"] else None
    index = df.index[WARM_UP:]
    return Result(trades, trade, pd.Series(equity, index), pd.Series(hold, index))


def drawdown(values: pd.Series) -> float:
    """The biggest fall from a high point, in percent (the start counts as a high point)."""
    peak = values.cummax().clip(lower=1)
    return float((1 - values / peak).max() * 100)


def summary(trades: list[tuple[Trade, Close]], equity: pd.Series, hold: pd.Series) -> dict:
    results = [c.return_pct for _, c in trades]
    wins = [r for r in results if r > 0]
    years = (equity.index[-1] - equity.index[0]) / pd.Timedelta(days=365.25)
    return {
        "from": equity.index[0].isoformat(), "to": equity.index[-1].isoformat(), "years": round(years, 1),
        "trades": len(results), "wins": len(wins), "losses": len(results) - len(wins),
        "winRate": round(100 * len(wins) / len(results), 1) if results else None,
        "returnPct": round((equity.iloc[-1] - 1) * 100, 1),
        "drawdownPct": round(drawdown(equity), 1),
        "averagePct": round(sum(results) / len(results), 2) if results else None,
        "holdReturnPct": round((hold.iloc[-1] - 1) * 100, 1),
        "holdDrawdownPct": round(drawdown(hold), 1),
    }


def missing_candles(candles: pd.DataFrame, market: Market) -> int | None:
    """Only for markets that never close: elsewhere a gap can be a normal closing time."""
    if market.hours["type"] != "always":
        return None
    return round((candles.index[-1] - candles.index[0]) / market.candle) + 1 - len(candles)


def report(candles: pd.DataFrame, market: Market) -> dict:
    """The full period first (the main result), then the last 3 years on their own."""
    result = run(candles, market)
    last3 = candles.index[-1] - pd.DateOffset(years=3)
    part = run(candles[candles.index >= last3 - WARM_UP * market.candle], market)
    yearly = []
    for year in sorted(set(result.equity.index.year)):
        before = result.equity[result.equity.index.year < year]
        before_hold = result.hold[result.hold.index.year < year]
        in_year = result.equity.index.year == year
        yearly.append({
            "year": int(year),
            "returnPct": round((result.equity[in_year].iloc[-1] / (before.iloc[-1] if len(before) else 1) - 1) * 100, 1),
            "holdPct": round((result.hold[in_year].iloc[-1] / (before_hold.iloc[-1] if len(before_hold) else 1) - 1) * 100, 1),
        })
    weekly = pd.DataFrame({"s": result.equity, "h": result.hold}).resample("W").last().dropna()
    d = market.decimals
    return {
        "market": market.id, "timeframe": market.timeframe, "strategy": market.strategy,
        "costs": {"feePercent": round(market.fee * 100, 6), "slippagePercent": round(market.slippage * 100, 6),
                  "spread": market.spread, "overnightCostPercent": round(market.overnight * 100, 6)},
        "candles": int(candles["closed"].sum()), "missingCandles": missing_candles(candles, market),
        "summary": summary(result.trades, result.equity, result.hold),
        "last3Years": summary(part.trades, part.equity, part.hold),
        "yearly": yearly,
        # Weekly points keep the file small; the drawdown above uses every candle
        "curve": [[t.strftime("%Y-%m-%d"), round((r.s - 1) * 100, 1), round((r.h - 1) * 100, 1)] for t, r in weekly.iterrows()],
        "trades": [
            {"signalTime": t.signal_time.isoformat(), "entryTime": t.entry_time.isoformat(), "entry": round(t.entry, d),
             "stop": round(t.stop, d), "target": round(t.target, d), "exitTime": c.exit_time.isoformat(),
             "exit": round(c.exit, d), "outcome": c.outcome, "returnPct": round(c.return_pct, 2)}
            for t, c in result.trades
        ],
        "openTrade": None if result.open_trade is None else {
            "entryTime": result.open_trade.entry_time.isoformat(), "entry": round(result.open_trade.entry, d),
            "stop": round(result.open_trade.stop, d), "target": round(result.open_trade.target, d)},
    }


def main() -> None:
    markets = load_markets()
    parser = argparse.ArgumentParser(description="Backtest one Trade Learn market")
    parser.add_argument("market", choices=[m.id for m in markets.values() if m.strategy and m.source])
    parser.add_argument("--start", default=FIRST_DAY, help="first day, e.g. 2020-01-01")
    parser.add_argument("--out", help="write the website's JSON file here")
    args = parser.parse_args()

    market = markets[args.market]
    data = report(load_candles(market, pd.Timestamp(args.start, tz="UTC")), market)
    for name in ("summary", "last3Years"):
        print(name, json.dumps(data[name], indent=2))
    print("yearly", *data["yearly"], sep="\n  ")
    print("candles", data["candles"], "missing", data["missingCandles"], "open trade", data["openTrade"])
    if args.out:
        assert all(math.isfinite(p) for row in data["curve"] for p in row[1:])
        with open(args.out, "w") as file:
            json.dump(data, file, separators=(",", ":"))


if __name__ == "__main__":
    main()
