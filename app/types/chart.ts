// What backend-chart-api sends (market_service.py and analysis.py). null = not enough data.

export type Num = number | null
export type Side = 'BUY' | 'SELL'
export type Rating = 'STRONG BUY' | 'BUY' | 'NEUTRAL' | 'SELL' | 'STRONG SELL'
export type ExitReason = 'TP' | 'SL' | 'EXIT'

export interface Candle {
  time: number
  open: number
  high: number
  low: number
  close: number
  volume?: Num
}

export interface LinePoint {
  time: number
  value?: number
}

/** One trade of the strategy, drawn on the chart. t2 = null while it is open. */
export interface Position {
  side: Side
  t1: number
  t2: number | null
  entry: number
  sl: number
  tp: number
  exit: Num
  reason: ExitReason | 'OPEN'
  r: Num
}

export interface Signal {
  side: Side
  time: string
  entry: number
  active: boolean
  sl?: number
  tp?: number
  exit?: number
  exit_time?: string
  reason?: ExitReason
  r?: number
}

export interface Trade {
  date: string
  side: Side
  entry: number
  sl: number
  tp: number
  exit: number
  reason: ExitReason
  r: number
}

export interface StructureSignal {
  time: number
  side: Side
  entry: number
  stop: number
  target: number
}

interface PriceZone { time: number; low: number; high: number; up: boolean }

export interface MarketStructure {
  events: { start: number; end: number; price: number; name: string; up: boolean }[]
  zones: PriceZone[]
  gap: PriceZone | null
  plan: StructureSignal | null
  signals: StructureSignal[]
  asOf: number
}

export interface ChartStructure {
  levels: { kind: 'Support' | 'Resistance'; price: number; radius: number; time: number }[]
  trends: { rising: boolean; points: LinePoint[] }[]
  events: { time: number; up: boolean; name: string }[]
  outline: { name: string; status: string; lines: LinePoint[][] } | null
}

export interface ChartData {
  symbol: string
  tz: string
  ref_price: number
  candle_seconds: number
  signal: Signal | null
  status: { title: string; title_km?: string; lines: string[]; lines_km?: string[]; tone: 'buy' | 'sell' | 'setup' | 'wait' | 'out' }
  recent_signals: { time: string; side: Side; entry: number; status: ExitReason | 'Open' | 'Skipped'; r: Num }[]
  metrics: {
    btcSource?: 'binance' | 'yahoo' | null
    received?: number
    btcClosedAt?: number
    btcCost?: number | null
    confirmation?: { m15: number; h1: number; volume: Num } | null
    price: number; trend: 'UP' | 'DOWN' | 'FLAT'; rsi: Num; atr: Num; last_closed: string
  }
  chart: {
    marketStructure?: MarketStructure | null
    structure?: ChartStructure | null
    patterns?: {
      shape: { name: string; detail: string; time: number } | null
      formation: { name: string; detail: string; points: LinePoint[]; level: number } | null
    }
    candles: Candle[]
    ema_fast: LinePoint[]
    ema_slow: LinePoint[]
    ema_long: LinePoint[]
    rsi: LinePoint[]
    positions: Position[]
  }
  backtest: {
    btcCost?: number | null
    comparison?: { from: string; rows: { trades: number; win: number; total: number; drawdown: number }[] } | null
    trades: number
    win_rate: Num
    total_r: Num
    avg_r: Num
    max_dd: Num
    from: string
    to: string
    candles: number
    equity: { time: number; value: number }[]
    list: Trade[]
  }
}

export interface LivePrice extends Candle {
  source?: string
  delay_min: number
}

export interface RatingGroup {
  score: number
  label: Rating
  items: { name: string; value: Num; action: 'BUY' | 'SELL' | 'NEUTRAL' }[]
}

export interface Level {
  price: number
  touches: number
  distance_atr: Num
}

export interface Seasonality {
  months: { name: string; avg: Num; up_pct: Num; years: number }[]
  weekdays: { name: string; avg: Num; up_pct: Num; days: number }[]
  from: string | null
  to: string | null
  current_month: string
}

export interface RelatedMarket {
  symbol: string
  name: string
  price: Num
  change_1d: Num
  change_1m: Num
  corr: Num
}

export interface ChartAnalysis {
  symbol: string
  tz: string
  updated: string
  rating: { score: number; label: Rating; buy: number; sell: number; neutral: number; averages: RatingGroup; oscillators: RatingGroup } | null
  timeframes: { timeframe: string; label: string; trend: 'UP' | 'DOWN' | 'FLAT'; rsi: Num; rating_label: Rating; price: number }[]
  bias: { label: Rating; agree: number; of?: number }
  levels: {
    pivots: Record<string, number>
    pivot_from: string
    resistance: Level[]
    support: Level[]
    high_52w: number
    low_52w: number
    range_pos: number
  } | null
  stats: {
    returns: { period: string; change_pct: Num }[]
    volatility_20d: Num
    volatility_1y: Num
    volatility_state: 'HIGH' | 'LOW' | 'NORMAL'
    atr_14: Num
    avg_range_20d: Num
    best_day: { date: string; change_pct: Num }
    worst_day: { date: string; change_pct: Num }
    seasonality: Seasonality
  } | null
  markets: RelatedMarket[]
  errors: string[]
}
