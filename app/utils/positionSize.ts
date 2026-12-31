// Position size for a normal purchase: no borrowed money, stop below the entry.

export interface PositionInput {
  balance: number
  riskPercent: number
  entry: number
  stop: number
  /** Per side */
  feePercent: number
  minimumOrder: number
  slippagePercent: number
  spread: number
  contractSize: number
  quantityStep: number
}

export type PositionField = 'balance' | 'risk' | 'entry' | 'stop' | 'fee' | 'minimum'

export interface PlannedPosition {
  size: number
  value: number
  /** Loss at the stop, costs included */
  loss: number
  costs: number
  /** The balance, not the risk, decided the size */
  capped: boolean
  tooSmall: boolean
}

export function positionErrors(p: PositionInput): PositionField[] {
  const errors: PositionField[] = []
  if (!(p.balance > 0)) errors.push('balance')
  if (!(p.riskPercent > 0 && p.riskPercent <= 100)) errors.push('risk')
  if (!(p.entry > 0)) errors.push('entry')
  if (!(p.stop > 0 && !(p.stop >= p.entry))) errors.push('stop')
  if (!(p.feePercent >= 0 && p.feePercent < 100)) errors.push('fee')
  if (!(p.minimumOrder >= 0)) errors.push('minimum')
  return errors
}

/** Same costs as the bot (backend-chart-api/learn/engine.py): fee, slippage and half the spread on each side. */
export function positionSize(p: PositionInput): PlannedPosition {
  const fee = p.feePercent / 100
  const slippage = p.slippagePercent / 100
  const buy = p.entry * (1 + slippage) + p.spread / 2
  const sell = p.stop * (1 - slippage) - p.spread / 2
  const lossPerUnit = buy - sell + fee * (buy + sell)

  const byRisk = (p.balance * p.riskPercent) / 100 / lossPerUnit
  const byBalance = p.balance / (buy * (1 + fee))
  const steps = Math.min(byRisk, byBalance) / p.contractSize / p.quantityStep
  // Always round down, so the risk is never higher than planned
  const size = Number((Math.floor(steps + 1e-9) * p.quantityStep).toFixed(8))
  const units = size * p.contractSize
  const value = units * buy
  return {
    size,
    value,
    loss: units * lossPerUnit,
    costs: units * (lossPerUnit - (p.entry - p.stop)),
    capped: byBalance < byRisk,
    tooSmall: size === 0 || value < p.minimumOrder,
  }
}
