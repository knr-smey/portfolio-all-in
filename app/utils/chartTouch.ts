import type { Candle, Position } from '~/types/chart'

export type ChartTouch = { trade: Position; reason: 'SL' | 'TP' }

/** A live touch is provisional until the strategy reports the exit. */
export function chartTouch(previous: ChartTouch | null, trade: Position | undefined, seconds: number, bar: Candle | null): ChartTouch | null {
  if (!trade || trade.t2 !== null) return null
  const last = previous?.trade
  if (last && last.t1 === trade.t1 && last.side === trade.side && last.entry === trade.entry
    && last.sl === trade.sl && last.tp === trade.tp) return previous

  // Entry is at the signal candle's close. Its earlier wicks cannot exit this trade.
  if (!bar || bar.time < trade.t1 + seconds) return null
  const buy = trade.side === 'BUY'
  const stop = buy ? bar.low <= trade.sl : bar.high >= trade.sl
  const target = buy ? bar.high >= trade.tp : bar.low <= trade.tp
  // Match the backtest's conservative rule when both levels appear in one bar.
  if (stop || target) return { trade, reason: stop ? 'SL' : 'TP' }
  return null
}
