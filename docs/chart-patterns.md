# Reading the BTC chart

Open the chart and select **Patterns** beside the moving averages. A dot marks a shape on the latest closed candle. For a recent breakout, the solid line connects swing points and the dashed line shows the confirmation price. The caption explains what matched. Patterns also draws triangles, flags and pennants. The caption distinguishes a forming pattern from a close beyond its boundary.

## Coverage

The [Master The Crypto guide](https://masterthecrypto.com/bitcoin-trading-chart-analysis/) describes many ways to read a chart. The thresholds below are project choices.

| Topic | Project support |
| --- | --- |
| Trend and momentum | Existing moving averages, RSI, MACD, ADX and Bollinger Bands in the chart or technical rating |
| Support and resistance | Existing swing levels and pivots in Analysis |
| Reversal formations | Double top, double bottom, head and shoulders and its inverse |
| Candle shapes | Doji, hammer, shooting star, bullish and bearish engulfing, morning and evening star |
| Other techniques | Cups with handles, Fibonacci levels and volume confirmation are outside this scanner |

## How a match is selected

The backend scans the latest 60 closed candles on the selected timeframe. It looks for highs and lows with two neighbours on each side, then compares alternating swings. The outer peaks or troughs must be within 25% of the formation depth. A head must extend at least another 25% beyond the shoulders. For uneven necklines the scanner uses the lower trough for tops or higher peak for bottoms.

The final swing must be among the last 16 bars. A close must cross the neckline within the last six bars and stay beyond it. The chart shows one qualifying formation, preferring the latest final swing, and at most one candle shape. A label can disappear as a formation ages or price crosses back. Refreshes follow the chart data request, not every live price tick.

The signal panel explains the EMA crossover, trend and RSI checks separately. These overlays have no effect on Telegram alerts, entry rules or backtest results. Their predictive performance has not been evaluated.

## Chart layers

The following controls work independently of Show trades. These overlays use up to 120 closed candles on the selected timeframe.

- **Levels** draws the nearest unbroken swing high above price and swing low below it. A line may be absent after a new high or low.
- **Zones** shades resistance red and support green. The half-width is 18% of the average high-to-low range of the last 14 bars.
- **Trendlines** connects rising lows or falling highs while the line remains intact within a small tolerance.
- **Patterns** outlines the latest qualifying consolidation using four alternating swings. Converging boundaries indicate a triangle. A strong preceding move can qualify a symmetrical triangle as a pennant or a countertrend parallel channel as a flag. The scanner checks closes for a break and drops stale or failed breakouts.
- **Breakouts & reversals** marks closes beyond the preceding 20-bar range. A break opposite another within 20 bars gets a reversal label. Nearby same-direction breaks are grouped. Up to three recent arrows appear. These range events are independent of pattern boundaries and do not predict future direction.
