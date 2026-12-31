// The markets come from the bot's own file, so the website and the bot always agree.
import raw from '../../../../backend-chart-api/learn/markets.json'

export interface LearnMarket {
  id: string
  enabled: boolean
  name: string
  symbol: string
  currency: string
  /** What the position size is counted in, e.g. BTC or lot */
  unit: string
  dataSource: { credit: string; creditUrl: string; licence: string; licenceUrl: string } | null
  timeframe: string
  priceDecimals: number
  contractSize: number
  quantityStep: number
  minimumOrder: number | null
  feePercent: number | null
  spread: number | null
  slippagePercent: number | null
  overnightCostPercent: number | null
}

export const markets: LearnMarket[] = raw
export const activeMarkets = markets.filter((m) => m.enabled)

export function findMarket(id: string) {
  return markets.find((m) => m.id === id)
}
