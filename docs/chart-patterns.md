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

## Market structure mode

The chart opens in Market structure when the API has enough completed candles. Turn it off to see the original EMA strategy and its pattern controls. The sidebar shows both FVG analysis and the EMA strategy. The Market structure checkbox only changes the drawings. The shared calculator defaults to the EMA stop or 1.5 × ATR. When an FVG plan is active, its stop distance is also selectable. Use the language button in the header to switch between English and Khmer. The browser remembers your choice. The backtest covers EMA only. Telegram uses the strategy saved in Admin → Trade.

The scanner reads up to 180 closed candles. A swing needs two bars on each side. Supply and demand span the outer wick of the most recent qualifying swing high or low. A wick through a swing with a close back inside marks a liquidity sweep. A close beyond a swing marks a break of structure (BOS). A change of direction is labelled CHoCH, or MSS if the opposite swing was swept first. These labels describe the scanner's rules.

A three-candle fair value gap (FVG) must finish on the break candle or within the next three bars. For a bullish gap, the third low exceeds the first high and the middle candle rises. A bearish gap reverses those conditions. The scanner watches the first touch for up to 20 bars. A BUY needs a close above the gap after entering it without reaching the lower edge. A SELL needs a close below it without reaching the upper edge. A failed first retest consumes the gap.

The entry marker uses that candle's close. The stop is the far gap edge and the target is twice the entry-to-stop distance (2R). A new swing break replaces the setup. A stop or target touch ends the projection. Older arrows mark historical signals. Prices are illustrative, with no execution costs or fills modeled. This rule has not been tested for profitability.

**Volume profile** splits the visible closed candles into 36 price bins. Each candle's volume is spread uniformly over its price range. POC is the highest-volume bin. VAH and VAL bound a contiguous area grown from POC to cover at least 70% of the estimated volume. The profile changes with zoom and scrolling and appears only when volume is available.


## Telegram alerts

In Admin → Trade, select **EMA only**, **Market structure (FVG) only** or **EMA + FVG**. Existing bots default to EMA only. Match the bot timeframe to the chart. Save the settings for each market separately. The bot works while the chart is closed.

The optional setup message announces a gap awaiting a retest. Confirmed entries include the entry close, stop, TP1 and TP2 guides and final TP. With results enabled, later closed candles can trigger milestone, stop, final target or invalidation messages. The stop takes precedence if a single candle touches both stop and target. No orders are placed. After a strategy or timeframe change, previously sent signals can still receive results.

Both strategies share the daily entry limit per market. When both trigger on the same candle, EMA is checked first. Setup and result messages do not count toward that limit. Telegram FVG times are candle opening times in UTC. The bot checks only the most recently closed candle for new entries and skips old entries. FVG alerts have no historical backfill. Results depend on the available 180-bar history and the worker being online.

## When a Telegram signal is not sent

These rules apply to EMA, FVG and ICT signals in Telegram. Paper trading and the signals drawn on the public chart do not use them.

- **Costs (Bitcoin only):** the target minus costs must be at least 1.25 times the stop plus costs. With a 2:1 target this means a stop of at least three times the cost, so $60 at the default $20 per BTC.
- **Daily loss limit:** after the results that closed today add up to the limit, 3R by default, no new signals are sent until midnight in Cambodia. Results of open signals still arrive. Resetting the signal count does not reset this. Change or clear the limit in Admin → Trade under Money and risk.
- **Opposite signals:** a BUY is not sent while a SELL of the same market is open, on any strategy or timeframe, and the other way round.

Admin → Trade shows how the sent signals ended. An invalidated FVG has no real fill, so its result is an estimate at that candle's close. A signal whose candles are no longer available is closed as unknown. Gold results exclude costs. Signals that closed before this was added have no saved result.

In the December 2023 – November 2026 BTC replay at $20 per BTC, the cost rule reduced the 5m FVG loss from 1,002R to 570R and the 5m EMA loss from 799R to 657R. Both still lost money.
