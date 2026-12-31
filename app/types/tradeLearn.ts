export interface TradeSummary {
  trades: number
  wins: number
  losses: number
  winRate: number | null
  returnPct: number
  drawdownPct: number
  holdReturnPct: number
  holdDrawdownPct?: number
}

export interface PaperTrade {
  signalTime: string
  entryTime: string
  entry: number
  stop: number
  target: number
  /** Missing while the trade is open */
  exitTime?: string
  exit?: number
  outcome?: string
  returnPct?: number
}

export interface Backtest {
  market: string
  timeframe: string
  costs: { feePercent: number; slippagePercent: number; spread: number; overnightCostPercent: number }
  candles: number
  missingCandles: number | null
  summary: TradeSummary & { from: string; to: string; years: number }
  last3Years: TradeSummary & { from: string; to: string }
  yearly: { year: number; returnPct: number; holdPct: number }[]
  /** [day, strategy %, buy-and-hold %] */
  curve: [string, number, number][]
  trades: PaperTrade[]
  openTrade: { entryTime: string; entry: number; stop: number; target: number } | null
}

export interface LiveResults {
  market: string
  /** null = the bot has not started yet */
  started: string | null
  updated?: string
  summary?: TradeSummary
  signals: PaperTrade[]
}
