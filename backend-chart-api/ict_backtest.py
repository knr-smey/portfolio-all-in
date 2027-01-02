"""Offline replay on consecutive Binance 5m spot CSVs. No database or Telegram."""
import argparse
from pathlib import Path

import pandas as pd

from backtest import run_backtest
from config import BTC_COST, ICT_SLIPPAGE, DEFAULT_SETTINGS
from market_structure import market_structure
from strategy import generate_signals
from ict import outcome, setups


def stats(results, signals, days):
    equity = peak = drawdown = won = lost = 0.
    wins = 0
    trades = len(results)
    for r in results:
        equity += r
        peak = max(peak, equity)
        drawdown = max(drawdown, peak - equity)
        if r > 0:
            wins += 1
            won += r
        else:
            lost -= r
    return [signals, trades, round(100*wins/trades, 2) if trades else None, round(equity, 3),
            round(won/lost, 3) if lost else None, round(drawdown, 3),
            round(equity/trades, 4) if trades else None, round(signals/days, 3)]


def fvg_candidates(df):
    bars = [{"time": i, "open": o, "high": h, "low": l, "close": c}
            for i, (o, h, l, c) in enumerate(zip(df.Open, df.High, df.Low, df.Close))]
    state = market_structure(bars, df.closed, replay=True, event_limit=len(df)*2)
    breaks = {e["end"] for e in state["events"] if e["name"] != "Liquidity sweep"}
    return [(s["time"], s) for s in state["signals"]], breaks


def replay(df, candidates, start, end, threshold, cost, minutes, breaks=None):
    bars = list(zip(range(len(df)), df.Open, df.High, df.Low))
    results = []
    signals = 0
    free = start
    for i, plan in candidates:
        if not free <= i < end:
            continue
        if threshold and (not plan["eligible"] or plan["score"] < threshold):
            continue
        signals += 1
        for k in range(i+1, end):
            result = outcome(plan, [bars[k]])
            if result:
                _, _, fill = result
            elif breaks and k in breaks:
                # FVG invalidations have no live fill. Model an exit at that close.
                fill = df.Close.iloc[k]
            else:
                continue
            free = k
            move = (fill - plan["entry"]) * (1 if plan["side"] == "BUY" else -1)
            results.append((move - cost) / (abs(plan["entry"] - plan["stop"]) + cost))
            break
        else:
            break
    return stats(results, signals, (end - start)*minutes/1440)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--sensitivity", action="store_true",
                        help="Compare ICT entry rules at half, full and double modeled costs")
    parser.add_argument("--start", default="2025-06-01")
    parser.add_argument("--split", default="2026-03-01")
    parser.add_argument("--end", default="2026-06-01")
    parser.add_argument("--slippage", type=float, default=ICT_SLIPPAGE, help="extra round-trip USD per BTC")
    args = parser.parse_args()
    if not 0 <= args.slippage < float("inf"):
        parser.error("Invalid slippage")
    cost = BTC_COST + args.slippage
    start, split, end = [pd.Timestamp(d, tz="UTC") for d in (args.start, args.split, args.end)]
    first = start - pd.Timedelta(days=7)
    files = [args.directory / f"BTCUSDT-5m-{d:%Y-%m}.csv" for d in
             pd.date_range(first.replace(day=1), end, freq="MS", inclusive="left")]
    raw = pd.concat(pd.read_csv(f, header=None, usecols=range(6)) for f in files)
    raw.columns = ["time", "Open", "High", "Low", "Close", "Volume"]
    # Binance spot archives switched from milliseconds to microseconds in 2025.
    stamps = raw.pop("time")
    raw.index = pd.to_datetime(stamps.where(stamps >= 10**14, stamps * 1000), unit="us", utc=True)
    raw = raw[(raw.index >= first) & (raw.index < end)]
    if not first < start < split < end or not raw.index.equals(pd.date_range(first, end, freq="5min", inclusive="left")):
        parser.error("Check dates and missing or duplicate candles")
    print("USD/BTC cost", cost, "including slippage", args.slippage)
    print("minutes,period,strategy,signals,closed,win%,netR,profitFactor,maxDD_R,avgR,signals/day")
    for minutes in (5, 15):
        df = raw.resample(f"{minutes}min").agg(dict(Open="first", High="max", Low="min", Close="last", Volume="sum"))
        df["closed"] = True
        if args.sensitivity:
            for fee in (cost / 2, cost, cost * 2):
                candidates = list(setups(df, minutes, fee))
                strict = [(i, p) for i, p in candidates if {"volume", "adx"} <= set(p["passed"])]
                for a, b in ((start, split), (split, end)):
                    begin, finish = df.index.searchsorted(a), df.index.searchsorted(b)
                    for threshold, entries, label in ((80, candidates, "80"), (70, candidates, "70"),
                                                      (65, candidates, "65"), (70, strict, "70+ADX+vol")):
                        print(minutes, a.date(), f"{label}@{fee:g}", *replay(
                            df, entries, begin, finish, threshold, fee, minutes), sep=",")
            continue
        candidates = list(setups(df, minutes, cost))
        gaps, breaks = fvg_candidates(df)
        settings = DEFAULT_SETTINGS.with_changes(symbol="BTCUSD", timeframe=f"{minutes}m", spread=cost)
        ema = generate_signals(df, settings)
        for a, b in ((start, split), (split, end)):
            begin, finish = df.index.searchsorted(a), df.index.searchsorted(b)
            baseline = run_backtest(ema.iloc[begin:finish], settings)
            moves = baseline.trades
            multiples = (moves.move - cost) / (moves.distance + cost)
            count = len(moves) + int(baseline.open_trade is not None)
            print(minutes, a.date(), "EMA", *stats(multiples, count, (b-a).days), sep=",")
            print(minutes, a.date(), "FVG", *replay(df, gaps, begin, finish, 0, cost, minutes, breaks), sep=",")
            for threshold in (70, 80, 90):
                print(minutes, a.date(), threshold, *replay(df, candidates, df.index.searchsorted(a),
                      df.index.searchsorted(b), threshold, cost, minutes), sep=",")


if __name__ == "__main__":
    main()
