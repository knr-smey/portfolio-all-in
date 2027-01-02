// Paper trading account of the dashboard. Trades come from Laravel's PaperController, oldest first.
import { PAPER_EXITS } from './signalBot'

export interface IctPaperTrade {
  time: number
  tf: string
  /** null = still open */
  result: string | null
  pnl: number | null
  plan: {
    side: string; score: number; entry: number; stop: number; target: number
    management?: string; initial_stop?: number; tp1?: number; quantity: string
    partial_qty?: string; realized?: string; fill?: number
  }
}

export interface PaperAccount {
  initial: number
  budgetBalance: number
  active: boolean
  running: boolean
  error: string | null
  history: IctPaperTrade[]
}

export const paperUsd = (v: number) => v.toLocaleString('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 4 })
export const paperExit = (trade: IctPaperTrade) => PAPER_EXITS[trade.plan.management ?? 'fixed']
/** Class for a profit or a loss */
export const paperTone = (v: number) => (v < 0 ? 'loss' : v > 0 ? 'gain' : '')
/** The stop was hit after break even or trailing had moved it */
export const stopMoved = ({ plan, result }: IctPaperTrade) => result === 'SL' && plan.initial_stop != null && plan.initial_stop !== plan.stop

/** Totals of a session. A partial profit of the open trade counts in `net`, not in the trades. */
export function paperStats(trades: IctPaperTrade[]) {
  const groups = new Map<string, { count: number; wins: number; net: number }>()
  let net = 0, peak = 0, drawdown = 0, wins = 0, count = 0
  const add = (amount: number) => {
    net += amount
    peak = Math.max(peak, net)
    drawdown = Math.max(drawdown, peak - net)
  }
  for (const trade of trades) {
    if (!trade.result) add(Number(trade.plan.realized ?? 0))
    if (trade.pnl == null) continue
    const key = `${trade.tf} · ${paperExit(trade)}`
    const group = groups.get(key) ?? { count: 0, wins: 0, net: 0 }
    const won = trade.pnl > 0 ? 1 : 0
    groups.set(key, { count: group.count + 1, wins: group.wins + won, net: group.net + trade.pnl })
    count++
    wins += won
    add(trade.pnl)
  }
  return { net, count, wins, drawdown, groups: [...groups] }
}
