// The lessons, in reading order. Lessons with a `market` show under that market.
import type { Lesson } from '../../types.ts'
import candles from './candles.ts'
import trend from './trend.ts'
import supportResistance from './support-resistance.ts'
import orderTypes from './order-types.ts'
import stopLoss from './stop-loss.ts'
import risk from './risk.ts'
import fees from './fees.ts'
import leverage from './leverage.ts'
import psychology from './psychology.ts'
import journal from './journal.ts'
import scams from './scams.ts'
import btcBasics from './btc-basics.ts'
import btcMarket from './btc-market.ts'
import btcSafety from './btc-safety.ts'

export const lessons: Lesson[] = [
  candles, trend, supportResistance, orderTypes, stopLoss, risk, fees, leverage, psychology, journal, scams,
  btcBasics, btcMarket, btcSafety,
]
