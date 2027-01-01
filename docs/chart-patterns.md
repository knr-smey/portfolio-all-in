# Reading the BTC chart

Open the chart and select **Patterns** beside the moving averages. A dot marks a shape on the latest closed candle. For a recent breakout, the solid line connects swing points and the dashed line shows the confirmation price. The caption explains what matched. The toggle hides both overlays and the caption.

## Coverage

The [Master The Crypto guide](https://masterthecrypto.com/bitcoin-trading-chart-analysis/) describes many ways to read a chart. The thresholds below are project choices.

| Topic | Project support |
| --- | --- |
| Trend and momentum | Existing moving averages, RSI, MACD, ADX and Bollinger Bands in the chart or technical rating |
| Support and resistance | Existing swing levels and pivots in Analysis |
| Reversal formations | Double top, double bottom, head and shoulders and its inverse |
| Candle shapes | Doji, hammer, shooting star, bullish and bearish engulfing, morning and evening star |
| Other techniques | This scanner does not identify flags, triangles, cups with handles, Fibonacci levels or volume confirmation |

## How a match is selected

The backend scans the latest 60 closed candles on the selected timeframe. It looks for highs and lows with two neighbours on each side, then compares alternating swings. The outer peaks or troughs must be within 25% of the formation depth. A head must extend at least another 25% beyond the shoulders. For uneven necklines the scanner uses the lower trough for tops or higher peak for bottoms.

The final swing must be among the last 16 bars. A close must cross the neckline within the last six bars and stay beyond it. The chart shows one qualifying formation, preferring the latest final swing, and at most one candle shape. A label can disappear as a formation ages or price crosses back. Refreshes follow the chart data request, not every live price tick.

The signal panel explains the EMA crossover, trend and RSI checks separately. These overlays have no effect on Telegram alerts, entry rules or backtest results. Their predictive performance has not been evaluated.
