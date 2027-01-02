"""
backtest.py - Test the strategy on past data.

Rules:
- Enter at the CLOSE of the signal candle. Only one trade at a time.
- Exit when the stop loss (SL) or take profit (TP) is hit.
- Early exit (setting exit_on_cross, on by default): close a BUY at the candle
  close when EMA 9 crosses back below EMA 21 ("stop buying"), and a SELL when
  it crosses back above ("stop selling").
- If SL and TP are both inside the same candle we cannot know which came
  first, so we count it as a LOSS (SL) to be conservative.
- If a candle OPENS beyond the SL (a price gap) we exit at the open price,
  which is worse than the SL - this is what happens in real trading.
- The spread (in $) is subtracted from every trade.

Results are measured in "R": 1R = the amount you risked on the trade.
+2R means you won twice your risk, -1R means you lost your full risk.

Run from the command line:
    python backtest.py --timeframe 1h
"""
import argparse
from dataclasses import dataclass

import pandas as pd

from assets import lot_size
from config import DEFAULT_SETTINGS, TIMEFRAMES
from strategy import BUY, NONE, SIGNAL_NAMES, generate_signals


@dataclass
class BacktestResult:
    trades: pd.DataFrame        # one row per finished trade
    equity: pd.Series           # cumulative R after each trade
    num_trades: int
    win_rate: float             # percent
    total_r: float
    avg_r: float
    max_drawdown_r: float
    open_trade: dict | None     # trade still running at the end of the data

    def summary(self) -> dict:
        return {
            "Trades": self.num_trades,
            "Win rate %": round(self.win_rate, 1),
            "Total R": round(self.total_r, 2),
            "Average R": round(self.avg_r, 3),
            "Max drawdown R": round(self.max_drawdown_r, 2),
        }


def run_backtest(df: pd.DataFrame, settings) -> BacktestResult:
    """df can be raw prices or already have signals (from generate_signals)."""
    if "signal" not in df.columns:
        df = generate_signals(df, settings)

    df = df[df["closed"]]          # only use finished candles
    trades = []
    pos = None                     # the open trade, or None when flat

    for time, row in df.iterrows():
        # ---- 1) Manage the open trade on this candle ----------------------
        if pos is not None:
            exit_price, reason = None, None
            if pos["side"] == BUY:
                if row["Open"] <= pos["sl"]:                    # gapped through SL
                    exit_price, reason = row["Open"], "SL"
                elif row["Low"] <= pos["sl"]:                   # SL hit (wins ties)
                    exit_price, reason = pos["sl"], "SL"
                elif row["High"] >= pos["tp"]:
                    exit_price, reason = pos["tp"], "TP"
            else:  # SELL
                if row["Open"] >= pos["sl"]:
                    exit_price, reason = row["Open"], "SL"
                elif row["High"] >= pos["sl"]:
                    exit_price, reason = pos["sl"], "SL"
                elif row["Low"] <= pos["tp"]:
                    exit_price, reason = pos["tp"], "TP"

            # Early exit ("stop buying / stop selling"): EMA 9 crossed back
            # against the trade on this closed candle -> exit at its close.
            if exit_price is None and getattr(settings, "exit_on_cross", False):
                against = row["cross_down"] if pos["side"] == BUY else row["cross_up"]
                if against:
                    exit_price, reason = row["Close"], "EXIT"

            if exit_price is not None:
                move = (exit_price - pos["entry"]) * pos["side"]   # $ per unit
                pnl = move - settings.cost                          # minus costs
                distance = abs(pos["entry"] - pos["sl"])
                risk = distance + settings.sizing_cost
                units = pos["lots"] * lot_size(settings.symbol)
                trades.append({
                    "date": pos["time"],
                    "side": SIGNAL_NAMES[pos["side"]],
                    "entry": round(pos["entry"], 2),
                    "sl": round(pos["sl"], 2),
                    "tp": round(pos["tp"], 2),
                    "exit": round(float(exit_price), 2),
                    "exit_date": time,
                    "reason": reason,
                    "result_r": round(pnl / risk, 3),
                    "move": move, "distance": distance,
                    # Use the model's rounded lots and unrounded prices, not rounded R.
                    "pnl_usd": round(pnl * units, 2),
                    "risk_usd": round(risk * units, 2),
                    "lots": pos["lots"],
                })
                pos = None

        # ---- 2) Open a new trade if flat and this candle has a signal ------
        if pos is None and row["signal"] != NONE:
            pos = {
                "time": time,
                "side": int(row["signal"]),
                "entry": float(row["Close"]),
                "sl": float(row["sl"]),
                "tp": float(row["tp"]),
                "lots": float(row["lots"]),
            }

    return _build_result(trades, pos)


def _build_result(trades: list, open_pos) -> BacktestResult:
    columns = ["date", "side", "entry", "sl", "tp", "exit", "exit_date", "reason", "result_r",
               "pnl_usd", "risk_usd", "lots", "move", "distance"]
    trades_df = pd.DataFrame(trades, columns=columns)

    if trades_df.empty:
        equity = pd.Series(dtype=float)
        return BacktestResult(trades_df, equity, 0, 0.0, 0.0, 0.0, 0.0, open_pos)

    r = trades_df["result_r"]
    equity = r.cumsum()
    equity.index = trades_df["exit_date"]
    # Drawdown = how far the equity fell from its highest point (start counts as 0)
    peak = equity.cummax().clip(lower=0)
    max_dd = float((peak - equity).max())

    return BacktestResult(
        trades=trades_df,
        equity=equity,
        num_trades=len(trades_df),
        win_rate=float((r > 0).mean() * 100),
        total_r=float(r.sum()),
        avg_r=float(r.mean()),
        max_drawdown_r=max_dd,
        open_trade=open_pos,
    )


def main():
    from data import DataError, load_prices

    parser = argparse.ArgumentParser(description="Backtest the EMA strategy")
    parser.add_argument("--symbol", default=DEFAULT_SETTINGS.symbol)
    parser.add_argument("--timeframe", default=DEFAULT_SETTINGS.timeframe, choices=list(TIMEFRAMES))
    parser.add_argument("--all", action="store_true", help="test every timeframe")
    args = parser.parse_args()

    timeframes = list(TIMEFRAMES) if args.all else [args.timeframe]
    for tf in timeframes:
        settings = DEFAULT_SETTINGS.with_changes(symbol=args.symbol, timeframe=tf)
        try:
            prices = load_prices(settings.symbol, tf)
        except DataError as exc:
            print(f"[{tf}] ERROR: {exc}")
            continue
        result = run_backtest(prices, settings)
        print(f"\n=== Backtest {settings.symbol} {tf} "
              f"({prices.index[0]:%Y-%m-%d} -> {prices.index[-1]:%Y-%m-%d}, {len(prices)} candles) ===")
        for key, value in result.summary().items():
            print(f"  {key:<16} {value}")
        if result.open_trade:
            print(f"  Open trade: {SIGNAL_NAMES[result.open_trade['side']]} "
                  f"from {result.open_trade['time']}")
        if not result.trades.empty:
            print("  Last trades:")
            print(result.trades.tail(5).drop(columns=["exit_date"]).to_string(index=False))


if __name__ == "__main__":
    main()
