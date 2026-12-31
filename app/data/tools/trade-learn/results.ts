// Backtest results, one file per market, written by `python -m learn.backtest` (see docs/trade-learn.md).
import type { Backtest } from '~/types/tradeLearn'

const files = import.meta.glob<Backtest>('./backtests/*.json', { eager: true, import: 'default' })

export function findBacktest(market: string): Backtest | undefined {
  return files[`./backtests/${market}.json`]
}
