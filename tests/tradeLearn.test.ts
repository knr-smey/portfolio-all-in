// Run with: npm test
import assert from 'node:assert/strict'
import { readFileSync, readdirSync } from 'node:fs'
import test from 'node:test'
import { lessons } from '../app/data/tools/trade-learn/en/lessons/index.ts'
import { positionErrors, positionSize } from '../app/utils/positionSize.ts'

const input = {
  balance: 1000, riskPercent: 1, entry: 50000, stop: 48000, feePercent: 0, minimumOrder: 5,
  slippagePercent: 0, spread: 0, contractSize: 1, quantityStep: 0.00001,
}

test('size without costs is risk divided by stop distance', () => {
  const p = positionSize(input)
  assert.equal(p.size, 0.005)
  assert.ok(Math.abs(p.loss - 10) < 1e-9)
  assert.ok(Math.abs(p.value - 250) < 1e-9)
  assert.equal(p.tooSmall || p.capped, false)
})

test('costs make the position smaller, and the loss stays inside the risk', () => {
  const p = positionSize({ ...input, feePercent: 0.1, slippagePercent: 0.05, spread: 0.01 })
  assert.ok(p.size < 0.005)
  assert.ok(p.loss <= 10 && p.loss > 9.9)
  assert.ok(p.costs > 0)
})

test('the balance is the limit: no borrowed money', () => {
  const p = positionSize({ ...input, stop: 49990, feePercent: 0.1 })
  assert.ok(p.capped)
  assert.ok(p.value * 1.001 <= 1000)
})

test('warns below the smallest order, which can be edited', () => {
  const small = { ...input, balance: 10 }
  assert.ok(positionSize(small).tooSmall)
  assert.equal(positionSize({ ...small, minimumOrder: 1 }).tooSmall, false)
  assert.ok(positionSize({ ...input, balance: 0.01, minimumOrder: 0 }).tooSmall) // size rounds down to 0
})

test('contract size: 1 lot of 100 units (sample numbers)', () => {
  // Risk 10,000 at 10 per unit = 1,000 units, but the balance only buys 500 units = 5 lots
  const p = positionSize({ ...input, balance: 1_000_000, entry: 2000, stop: 1990, contractSize: 100, quantityStep: 0.01 })
  assert.equal(p.size, 5)
  assert.ok(p.capped)
  assert.ok(Math.abs(p.value - p.size * 100 * 2000) < 1e-6)
})

test('wrong input is named', () => {
  assert.deepEqual(positionErrors(input), [])
  assert.deepEqual(positionErrors({ ...input, stop: 50000 }), ['stop'])
  assert.deepEqual(positionErrors({ ...input, balance: NaN, riskPercent: 101, feePercent: -1 }), ['balance', 'risk', 'fee'])
})

test('every lesson has 5 good questions', () => {
  assert.equal(new Set(lessons.map((l) => l.slug)).size, lessons.length)
  assert.equal(lessons.filter((l) => !l.market).length, 11)
  for (const { slug, quiz } of lessons) {
    assert.equal(quiz.length, 5, slug)
    for (const q of quiz) {
      assert.equal(new Set(q.options).size, 3, q.question)
      assert.ok(q.options[q.answer] && q.why, q.question)
    }
    assert.ok(new Set(quiz.map((q) => q.answer)).size > 1, `${slug}: the right answer is always in the same place`)
  }
})

test('market lessons and backtests belong to a real market', () => {
  const markets = JSON.parse(readFileSync('backend-chart-api/learn/markets.json', 'utf8'))
  const ids = markets.map((m: { id: string }) => m.id)
  for (const l of lessons) assert.ok(!l.market || ids.includes(l.market), l.slug)
  for (const file of readdirSync('app/data/tools/trade-learn/backtests')) {
    const id = file.replace('.json', '')
    const data = JSON.parse(readFileSync(`app/data/tools/trade-learn/backtests/${file}`, 'utf8'))
    const market = markets.find((m: { id: string }) => m.id === id)
    assert.equal(data.market, id)
    assert.equal(data.trades.length, data.summary.trades)
    // Changed a cost? Then run the backtest again
    assert.equal(data.costs.feePercent, market.feePercent)
    assert.equal(data.costs.slippagePercent, market.slippagePercent)
    assert.deepEqual(data.strategy, market.strategy)
  }
})
