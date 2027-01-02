# BTC ICT + SMC paper trading

After deploying the Laravel migration and the updated chart services, open **Admin → Signal bots → Bitcoin**. Select **ICT + SMC**, **Paper trading**, 5m or 15m, the minimum score and the checks to include. Enable **Run paper trading** and save. The starting score is 80. Selecting ICT does not place exchange orders. Existing bot settings stay in effect until you save a change.

Paper mode replaces the active BTC alert strategy and pauses Telegram messages for that bot, including results from earlier strategies. The dashboard shows the latest evaluated candle, current setup or open plan, and cumulative simulated P&L across all settings for that timeframe and mode. The bot resumes tracking the other mode when switched back. Missing history expires a trade without inventing P&L. Telegram mode requires credentials and an explicit mode selection. It shares the daily entry limit with EMA and FVG. Paper trades use no Telegram quota. The public EMA and FVG chart markers remain separate.

The worker reads cached prices and considers only closed candles. It stores a dashboard summary and one row per simulated or notified entry in chart.ict_signals, including the score, checks, prices, quantity and cost assumptions. The offline replay writes no candles to PostgreSQL.

## Model assumptions

These are implementation choices for this experiment. The score measures rule agreement and has no probability interpretation.

- A close beyond the preceding 20-bar range establishes a break. A reversal of the previous break direction is labelled CHoCH. The other breaks are BOS.
- An order block spans the most recent opposite candle within ten bars before the break. A three-candle gap requires a middle candle in the break direction and can form at the break or within three bars.
- The first touch of either zone must hold its far edge and close back outside in the break direction within 20 candles. A new break replaces the setup. BUY closes must be at or below the 50-bar midpoint and SELL closes at or above it.
- Entry is the confirmation close. SL is 0.25 ATR beyond the zone and TP is twice the price distance to SL. Estimated net reward divided by stop risk including costs must reach 1.25. A gap through SL fills at the open. SL wins a same-bar tie.
- Structure and net reward/risk carry 15 and 10 mandatory points. Optional points are 20 for unanimous EMA 9/21 direction on completed 15m, 1h and 4h candles, 15 for a reclaim of the opposite 20-bar extreme within 20 candles before or at the break, 10 for a block retest, 15 for a gap retest, 10 for volume above the previous 20-bar average, and 5 for ADX 14 of at least 25. Removing a check removes its weight from the numerator and denominator. Remaining points are scaled to 100 and rounded down.
- The worker accepts a new setup only before the next candle closes. It tracks one open ICT trade per BTC mode. It estimates size from the saved account and risk, rounded down to six BTC decimals.

## One-year replay

The [Binance BTCUSDT spot archive](https://data.binance.vision/?prefix=data/spot/monthly/klines/BTCUSDT/5m/) provided 105,120 consecutive five-minute candles from June 2025 through May 2026 plus seven warm-up days. The final three months were reserved for a separate evaluation. Rules and thresholds stayed the same. Both periods started flat. All checks were enabled. Each strategy ran independently with no daily cap. Net outcomes use a fixed risk unit per trade. For example, at a constant $1 risk, the net R column has the same numerical value in dollars before quantity rounding.

The replay assumes $20 per BTC for spread and fees plus $5 for slippage per round trip for **all** strategies. Live ICT uses BTC_ROUND_TRIP_COST_USD and BTC_ICT_SLIPPAGE_USD. Live EMA and FVG use only the first setting. The FVG comparison models an invalidation as an exit at the candle close. Live invalidation alerts do not assume a fill. The simulation uses spot candles for both directions and omits funding, borrow costs, latency and venue minimums. Offline indicators have longer history than the live rolling window.

**Interpretation.** All three 5m thresholds lost money in the final period. The positive 15m results at 70 and 80 came from only eight and five trades. At 80, the 15m model produced just 13 trades over the year. The evidence is too sparse to establish a reliable advantage. A dash indicates an undefined metric. Profit factor is gross wins divided by absolute gross losses after modeled costs.

### Reserved period · March–May 2026

| TF | Model | Entries | Closed | Win % | Net R | Profit factor | Max drawdown R | Avg R | Entries/day |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5m | EMA | 539 | 539 | 31.54 | -81.91 | 0.745 | 86.796 | -0.152 | 5.859 |
| 5m | FVG | 520 | 519 | 36.8 | -136.717 | 0.555 | 137.473 | -0.2634 | 5.652 |
| 5m | ICT 70 | 9 | 9 | 11.11 | -6.561 | 0.18 | 8.0 | -0.729 | 0.098 |
| 5m | ICT 80 | 4 | 4 | 0.0 | -4.0 | 0.0 | 4.0 | -1.0 | 0.043 |
| 5m | ICT 90 | 1 | 1 | 0.0 | -1.0 | 0.0 | 1.0 | -1.0 | 0.011 |
| 15m | EMA | 169 | 169 | 30.18 | -19.78 | 0.808 | 28.151 | -0.117 | 1.837 |
| 15m | FVG | 160 | 160 | 35.0 | -33.675 | 0.646 | 39.09 | -0.2105 | 1.739 |
| 15m | ICT 70 | 8 | 8 | 62.5 | 5.554 | 2.851 | 3.0 | 0.6943 | 0.087 |
| 15m | ICT 80 | 5 | 5 | 80.0 | 5.664 | 6.664 | 1.0 | 1.1328 | 0.054 |
| 15m | ICT 90 | 0 | 0 | — | 0.0 | — | 0.0 | — | 0.0 |

### Initial period · June 2025–February 2026

| TF | Model | Entries | Closed | Win % | Net R | Profit factor | Max drawdown R | Avg R | Entries/day |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5m | EMA | 1634 | 1634 | 30.11 | -267.521 | 0.734 | 271.554 | -0.1637 | 5.985 |
| 5m | FVG | 1350 | 1350 | 39.41 | -250.009 | 0.672 | 253.613 | -0.1852 | 4.945 |
| 5m | ICT 70 | 30 | 30 | 23.33 | -11.852 | 0.485 | 13.402 | -0.3951 | 0.11 |
| 5m | ICT 80 | 9 | 9 | 33.33 | -1.14 | 0.81 | 4.0 | -0.1267 | 0.033 |
| 5m | ICT 90 | 0 | 0 | — | 0.0 | — | 0.0 | — | 0.0 |
| 15m | EMA | 532 | 532 | 32.52 | -11.93 | 0.96 | 29.94 | -0.0224 | 1.949 |
| 15m | FVG | 432 | 432 | 41.44 | -20.091 | 0.914 | 42.175 | -0.0465 | 1.582 |
| 15m | ICT 70 | 15 | 15 | 46.67 | 2.637 | 1.33 | 2.732 | 0.1758 | 0.055 |
| 15m | ICT 80 | 8 | 8 | 50.0 | 1.945 | 1.486 | 2.0 | 0.2431 | 0.029 |
| 15m | ICT 90 | 1 | 1 | 100.0 | 1.308 | — | 0.0 | 1.3079 | 0.004 |

## Repeat locally

Extract monthly BTCUSDT-5m-YYYY-MM.csv files for May 2025 through May 2026 from Binance into a local folder. From backend-chart-api with the project dependencies installed, run the command below. The runner checks timestamps and rejects missing or duplicate bars. The input format uses microsecond timestamps.

```sh
BTC_ROUND_TRIP_COST_USD=20 python ict_backtest.py /path/to/csv-folder --slippage 5
```

## Three-year entry and cost review

The [48 scenario results](btc-ict-sensitivity.csv) cover 1 December 2023 through 30 November 2026. The first two years and final year start flat independently. These windows overlap earlier experiments, so the final year is a retrospective check. The comparison uses the same Binance spot history, seven warm-up days, 315,648 five-minute bars in the study and 15m aggregation. The archive reader accepts millisecond timestamps before 2025 and microseconds thereafter.

| Timeframe and score | Dec 2023 – Nov 2025 closed | Net R | Dec 2025 – Nov 2026 closed | Net R | Final year max drawdown R |
|---|---:|---:|---:|---:|---:|
| 5m 80 | 26 | +3.162 | 11 | −8.588 | 8.588 |
| 5m 70 | 76 | −7.665 | 30 | −17.244 | 18.816 |
| 5m 65 | 131 | −9.264 | 53 | −19.443 | 23.055 |
| 5m 70 + mandatory ADX and volume | 21 | −5.590 | 18 | −7.795 | 10.149 |
| 15m 80 | 15 | +1.711 | 9 | +6.263 | 1.000 |
| 15m 70 | 30 | +0.313 | 22 | +6.750 | 6.398 |
| 15m 65 | 63 | −2.503 | 36 | +1.114 | 10.398 |
| 15m 70 + mandatory ADX and volume | 13 | −1.863 | 10 | +6.224 | 2.556 |

The table uses $25 modeled cost per BTC including slippage. Each row was also replayed at $12.50 and $50. Cost changes which setups meet the net reward requirement. The 5m alternatives lost money in the final year. On 15m, a threshold of 70 generated more entries but increased drawdown. At $50 both 70 and 80 lost money in the first two years. No threshold was changed automatically. The mandatory ADX and volume variant is an offline experiment only.

To reproduce with extracted BTCUSDT 5m files from November 2023 through November 2026, run from backend-chart-api.

```sh
BTC_ROUND_TRIP_COST_USD=20 python ict_backtest.py /path/to/csv-folder --start 2023-12-01 --split 2025-12-01 --end 2026-12-01 --slippage 5 --sensitivity
```

## Exness and data quality

In Admin → Signal bots → Bitcoin select the account and enter a representative simultaneous Ask minus Bid in USD per BTC. Blank uses the server cost estimate. The spread is manual and changes over time. The selected profile applies to new BTC signals only. The chart calculator has its own independent controls. The public backtest uses the server estimate. No MetaTrader connection is made.

[Exness contract specifications](https://get.exness.help/hc/en-us/articles/17854191888540-Cryptocurrencies) list 1 BTC per Standard lot and 0.01 BTC per MT5 Standard Cent lot. The profiles model zero separate commission and round down to 0.01 lots with a 200-lot cap. An entry smaller than 0.01 lot is skipped. Enter USD, including for a cent account with a USC balance divided by 100. Verify the account's volume step in MetaTrader. Margin availability is not simulated. The replay uses normalized risk units without lot size limits or actual broker fills.

The analysis feed remains Binance BTCUSDT. Prices can differ from the broker CFD. Yahoo fallback or an outdated Binance candle snapshot pauses the BTC worker. The chart also hides active signals when the browser loses its live price feed. The browser and worker check their own connections independently.
