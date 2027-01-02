<script setup lang="ts">
// How the rules did on past prices: totals, a line of the running result, and every trade.
import type { ChartData } from '~/types/chart'

const props = defineProps<{ backtest: ChartData['backtest'] }>()
const { text: chartText, tr } = useChartLanguage()
const text = computed(() => chartText.value.backtest)

const W = 720
const H = 180
const PAD = 8

const stats = computed(() => {
  const b = props.backtest
  return [
    { label: text.value.stats.trades, value: String(b.trades) },
    { label: text.value.stats.winRate, value: `${formatNumber(b.win_rate, 1)}%` },
    { label: text.value.stats.total, value: `${formatSigned(b.total_r)}R`, color: gainClass(b.total_r) },
    { label: text.value.stats.average, value: `${formatSigned(b.avg_r, 3)}R`, color: gainClass(b.avg_r) },
    { label: text.value.stats.drawdown, value: `${formatNumber(b.max_dd)}R` },
  ]
})

const equity = computed(() => {
  const values = props.backtest.equity.map((p) => p.value)
  const max = Math.max(0, ...values)
  const min = Math.min(0, ...values)
  const y = (v: number) => PAD + ((max - v) / (max - min || 1)) * (H - PAD * 2)
  const x = (i: number) => (i / Math.max(1, values.length - 1)) * W
  return { line: values.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' '), zero: y(0) }
})
</script>

<template>
  <div class="backtest">
    <p class="muted">{{ text.info(formatNumber(backtest.candles, 0), backtest.from, backtest.to) }}. {{ text.note }}</p>

    <p v-if="backtest.btcCost != null" class="muted">
      {{ tr('Estimated round-trip cost per BTC', 'ថ្លៃចូលនិងចេញប៉ាន់ស្មានក្នុង ១ BTC') }} · ${{ formatNumber(backtest.btcCost) }}
    </p>
    <ChartPanel v-if="backtest.comparison" :title="tr('BTC 5m · Entry comparison', 'BTC 5m · ប្រៀបធៀបការចូល')">
      <p class="muted">{{ backtest.comparison.from }} · {{ tr('Both start flat after warm-up. Filtered entries require matching 15m and 1h EMA 20/50 trends and volume above the prior 20-bar average. Backtest only.', 'ចាប់ផ្ដើមដោយគ្មានការជួញដូរបើក។ តម្រូវឱ្យ EMA 20/50 លើ 15m និង 1h ស្របទិស និងបរិមាណលើសមធ្យម ២០ ទៀនមុន។ សម្រាប់ Backtest ប៉ុណ្ណោះ។') }}</p>
      <div class="compare">
        <div v-for="(row, i) in backtest.comparison.rows" :key="i">
          <strong>{{ i ? tr('EMA + trend + volume', 'EMA + និន្នាការ + បរិមាណ') : 'EMA' }}</strong>
          <ChartFacts :facts="[
            { label: text.stats.trades, value: String(row.trades) },
            { label: text.stats.winRate, value: row.trades ? formatNumber(row.win, 1) + '%' : '—' },
            { label: text.stats.total, value: formatSigned(row.total) + 'R', color: gainClass(row.total) },
            { label: text.stats.drawdown, value: formatNumber(row.drawdown) + 'R' },
          ]" />
        </div>
      </div>
    </ChartPanel>

    <dl class="card stats">
      <div v-for="stat in stats" :key="stat.label">
        <dt>{{ stat.label }}</dt>
        <dd :class="stat.color">{{ stat.value }}</dd>
      </div>
    </dl>

    <ChartPanel v-if="backtest.trades" :title="text.equity">
      <svg :viewBox="`0 0 ${W} ${H}`" class="equity" preserveAspectRatio="none" role="img" :aria-label="text.equityLabel(formatSigned(backtest.total_r))">
        <line x1="0" :x2="W" :y1="equity.zero" :y2="equity.zero" class="equity__zero" />
        <polyline :points="equity.line" class="equity__line" />
      </svg>
    </ChartPanel>

    <ChartPanel :title="text.trades">
      <p v-if="!backtest.list.length" class="muted">{{ text.none }}</p>
      <div v-else class="scroll" tabindex="0" role="region" :aria-label="text.trades">
        <table>
          <thead>
            <tr><th v-for="column in text.columns" :key="column" scope="col">{{ column }}</th></tr>
          </thead>
          <tbody>
            <tr v-for="t in backtest.list" :key="t.date + t.side">
              <td>{{ t.date }}</td>
              <td :class="t.side === 'BUY' ? 'is-up' : 'is-down'">{{ t.side }}</td>
              <td>{{ formatNumber(t.entry) }}</td>
              <td>{{ formatNumber(t.sl) }}</td>
              <td>{{ formatNumber(t.tp) }}</td>
              <td>{{ formatNumber(t.exit) }}</td>
              <td>{{ chartText.signal.outcome[t.reason] }}</td>
              <td :class="gainClass(t.r)">{{ formatSigned(t.r) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </ChartPanel>
  </div>
</template>

<style scoped>
.compare {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
  gap: 24px;
}
.compare strong { display: block; margin-bottom: 12px; }

.backtest {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
}

.muted {
  font-size: 0.9rem;
}

.stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
  gap: 16px;
  padding: 20px;
}

.stats dt {
  color: var(--muted);
  font-size: 0.8rem;
}

.stats dd {
  font-family: var(--font-mono);
  font-size: 1.15rem;
  font-weight: 500;
}

.equity {
  width: 100%;
  height: 180px;
}

.equity__zero {
  stroke: var(--line);
  vector-effect: non-scaling-stroke;
}

.equity__line {
  fill: none;
  stroke: var(--accent);
  stroke-width: 2;
  stroke-linejoin: round;
  vector-effect: non-scaling-stroke;
}

.scroll {
  max-height: 420px;
  overflow: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.82rem;
  white-space: nowrap;
}

th {
  position: sticky;
  top: 0;
  background: var(--surface);
  color: var(--muted);
  font-weight: 500;
}

th,
td {
  padding: 8px 14px 8px 0;
  border-bottom: 1px solid var(--line);
  text-align: left;
}

td {
  font-family: var(--font-mono);
}
</style>
