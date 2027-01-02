# BTC 5-minute entry comparison

In the chart, select BTC and 5m, then open Backtest. The comparison replays the candles currently loaded. Both rows start without an open position after 612 five-minute bars, enough to build 50 complete hourly candles even when the data starts partway through an hour. The separate full-history EMA statistics can cover more candles.

The filtered row requires all of the following at the signal close.

- The existing EMA, trend and RSI rules produce an entry.
- On both 15m and 1h, EMA 20 is above EMA 50 for BUY or below EMA 50 for SELL. Only complete higher-timeframe candles are used.
- The closed 5m candle's volume exceeds the average of the previous 20 candles. A missing or zero baseline cannot confirm an entry.

The filters affect the comparison only. Telegram and the main chart retain their existing entry rules. FVG trades are separate from this EMA comparison.

## Historical check

Source data came from the [Binance BTCUSDT spot monthly archive](https://data.binance.vision/?prefix=data/spot/monthly/klines/BTCUSDT/5m/). The five monthly files from July through November 2026 contained 44,064 consecutive five-minute candles. July 1–3 provided indicator history. The second time window used the same rules without retuning. Each window started flat, kept earlier indicator history and excluded any position still open at the end. Times are UTC.

| 2026 window | Rules | Closed trades | Win rate | Total R | Max drawdown R |
| --- | --- | ---: | ---: | ---: | ---: |
| Jul 4 – Sep 30 | EMA | 547 | 29.62% | −117.36 | 122.51 |
| Jul 4 – Sep 30 | Filtered | 149 | 32.89% | −21.80 | 26.74 |
| Oct 1 – Nov 30 | EMA | 385 | 32.99% | −31.52 | 40.67 |
| Oct 1 – Nov 30 | Filtered | 115 | 32.17% | −11.00 | 17.29 |

Both strategies lost money in both periods. The filter reduced trade count and drawdown. In the later period it also increased the average loss per trade from about 0.082R to 0.096R. The results do not support enabling it for Telegram.

## Cost and timing assumptions

The simulation enters at the candle close, models both directions using spot prices and allows one position at a time. It uses the existing ATR stops and targets, opposite-cross exits and stop-first rule when both levels are touched. It excludes funding, borrowing, execution latency and variable slippage. The daily Telegram limit is separate from the simulation.

BTC_ROUND_TRIP_COST_USD sets a flat estimate for combined spread and fees per whole BTC for entry and exit together. The run used the default $20 estimate. Adjust the root .env and recreate the chart services to change it. The value is an assumption and is independent of the exchange's actual fees.

For new BTC signals, 1R includes the stop distance plus estimated costs. The quantity is rounded down to six decimal places. A gap past the stop can still lose more than 1R. FVG milestone estimates assume the entire position exits at that level. Do not add the milestones together.

New BTC entry and setup messages expire at the next candle close or after 30 minutes, whichever comes first. Existing result notifications follow their own timing rules.
