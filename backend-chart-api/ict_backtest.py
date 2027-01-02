"""Offline replay on consecutive Binance 5m spot CSVs. No database or Telegram."""
import argparse
from decimal import Decimal

from ict_management import WINDOW, MODES, advance, prepare
from strategy import btc_size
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


def rolling_setups(df, minutes, cost):
    # Breaks and retests are local. Recompute every candidate with the worker's
    # window before applying any score, ATR or higher-timeframe filter.
    for i, _ in setups(df, minutes, cost):
        if i < WINDOW - 1:
            continue
        window = df.iloc[i-WINDOW+1:i+1]
        for j, plan in setups(window, minutes, cost):
            if j == WINDOW - 1:
                yield i, plan


def managed_replay(bars, entries, begin, end, mode, score, cost, minutes, budget, profile):
    free, count = begin, 0
    results = []
    for i, signal in entries:
        if not free <= i < end or not signal["eligible"] or signal["score"] < score:
            continue
        plan = prepare(signal, mode, cost)
        if not plan:
            continue
        qty, risk = btc_size(budget, plan["entry"], plan["stop"], cost, profile)
        if not qty:
            continue
        plan.update(quantity=str(qty), step={"standard": "0.01", "cent": "0.0001"}.get(profile, "0.000001"))
        count += 1
        result = advance(plan, (bars[k] for k in range(i+1, end)))
        if not result:
            break
        free, _, _, pnl = result
        results.append(float(pnl / risk))
    return stats(results, count, (end-begin)*minutes/1440)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--management", action="store_true", help="Compare paper exits on rolling windows")
    parser.add_argument("--budget", type=Decimal, default=Decimal("10"), help="USD per paper trade")
    parser.add_argument("--profile", choices=("generic", "standard", "cent"), default="generic")
    parser.add_argument("--sensitivity", action="store_true",
                        help="Compare ICT entry rules at half, full and double modeled costs")
    parser.add_argument("--start", default="2025-06-01")
    parser.add_argument("--split", default="2026-03-01")
    parser.add_argument("--end", default="2026-06-01")
    parser.add_argument("--slippage", type=float, default=ICT_SLIPPAGE, help="extra round-trip USD per BTC")
    args = parser.parse_args()
    if not 0 <= args.slippage < float("inf"):
        parser.error("Invalid slippage")
    if not args.budget.is_finite() or args.budget <= 0 or (args.management and args.sensitivity):
        parser.error("Use a positive budget and one comparison mode")
    cost = BTC_COST + args.slippage
    start, split, end = [pd.Timestamp(d, tz="UTC") for d in (args.start, args.split, args.end)]
    first = start - pd.Timedelta(days=21)  # enough for WINDOW on 15m too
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
        if args.management:
            entries = list(rolling_setups(df, minutes, cost))
            bars = list(zip(range(len(df)), df.Open, df.High, df.Low, df.Close))
            for a, b in ((start, split), (split, end)):
                for threshold in (70, 80):
                    for mode in MODES:
                        print(minutes, a.date(), f"{mode}-{threshold}", *managed_replay(
                            bars, entries, df.index.searchsorted(a), df.index.searchsorted(b),
                            mode, threshold, cost, minutes, args.budget, args.profile), sep=",")
            continue
        if args.sensitivity:
            for fee in (cost / 2, cost, cost * 2):
                candidates = list(rolling_setups(df, minutes, fee))
                strict = [(i, p) for i, p in candidates if {"volume", "adx"} <= set(p["passed"])]
                for a, b in ((start, split), (split, end)):
                    begin, finish = df.index.searchsorted(a), df.index.searchsorted(b)
                    for threshold, entries, label in ((80, candidates, "80"), (70, candidates, "70"),
                                                      (65, candidates, "65"), (70, strict, "70+ADX+vol")):
                        print(minutes, a.date(), f"{label}@{fee:g}", *replay(
                            df, entries, begin, finish, threshold, fee, minutes), sep=",")
            continue
        candidates = list(rolling_setups(df, minutes, cost))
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
