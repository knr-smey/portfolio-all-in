<script setup lang="ts">
// What the strategy says now, the lot size calculator, and the latest signals.
import type { ChartData } from '~/types/chart'
import type { Fact } from './ChartFacts.vue'
import { chartText } from '~/data/tools/chart'

const props = defineProps<{ data: ChartData; touch?: 'SL' | 'TP'; price: number | null; unitsPerLot: number }>()
const text = chartText.signal

const open = computed(() => (props.data.signal?.active ? props.data.signal : null))

const facts = computed<Fact[]>(() => {
  const { signal, metrics } = props.data
  const market: Fact[] = [
    { label: text.trend, value: metrics.trend, color: { UP: 'is-up', DOWN: 'is-down', FLAT: '' }[metrics.trend] },
    { label: text.atr, value: formatNumber(metrics.atr) },
    { label: text.lastClosed, value: metrics.last_closed },
  ]
  if (!signal) return market
  if (signal.active) {
    const gain = ((props.price ?? metrics.price) - signal.entry) * (signal.side === 'BUY' ? 1 : -1)
    return [
      { label: text.entry, value: formatNumber(signal.entry) },
      { label: text.stopLoss, value: formatNumber(signal.sl), color: 'is-down' },
      { label: text.takeProfit, value: formatNumber(signal.tp), color: 'is-up' },
      { label: text.nowVsEntry, value: formatSigned(gain), color: gainClass(gain) },
      ...market,
    ]
  }
  return [
    ...market,
    { label: text.lastTrade, value: `${signal.side} ${signal.time}` },
    { label: text.closedBy, value: signal.reason ? text.outcome[signal.reason] : '—' },
    { label: text.result, value: `${formatSigned(signal.r)}R`, color: gainClass(signal.r) },
  ]
})

// An open trade has its own stop; otherwise use the strategy's rule: 1.5 × ATR
const stopDistance = computed(() =>
  open.value?.sl ? Math.abs(open.value.entry - open.value.sl) : (props.data.metrics.atr ?? 0) * 1.5,
)
</script>

<template>
  <div class="grid">
    <ChartPanel :title="'EMA strategy · ' + text.now" :note="touch ? text.pending : open ? text.openTrade : undefined">
      <div v-if="touch" role="status">
        <p class="status" :class="touch === 'SL' ? 'is-down' : 'is-up'">{{ text.touched[touch] }}</p>
        <p class="muted">{{ text.checking }}</p>
      </div>
      <div v-else>
        <p class="status" :class="{ 'is-up': open?.side === 'BUY', 'is-down': open?.side === 'SELL' }">{{ data.status.title }}</p>
        <p v-for="line in data.status.lines" :key="line" class="muted">{{ line }}</p>
      </div>
      <ChartFacts :facts="facts" />
    </ChartPanel>

    <ChartLotSize :stop-distance="stopDistance" :units-per-lot="unitsPerLot" />

    <ChartPanel :title="text.recent">
      <p v-if="!data.recent_signals.length" class="muted">{{ text.none }}</p>
      <ul v-else class="recent">
        <li v-for="s in data.recent_signals.slice(0, 8)" :key="s.time" class="recent__row">
          <span class="recent__side" :class="s.side === 'BUY' ? 'is-up' : 'is-down'">{{ s.side }}</span>
          <span>
            <span class="mono">{{ formatNumber(s.entry) }}</span>
            <small class="muted">{{ s.time }}</small>
          </span>
          <span class="recent__result">
            {{ touch && s.status === 'Open' ? text.pending : text.outcome[s.status] }}
            <small v-if="s.r != null" class="mono" :class="gainClass(s.r)">{{ formatSigned(s.r) }}R</small>
          </span>
        </li>
      </ul>
    </ChartPanel>
  </div>
</template>

<style scoped>
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr));
  gap: 16px;
}

.status {
  margin-bottom: 6px;
  font-size: 1.1rem;
  font-weight: 700;
}

.muted {
  font-size: 0.9rem;
}

.mono {
  font-family: var(--font-mono);
}

.recent {
  display: grid;
  gap: 12px;
  padding: 0;
  list-style: none;
  font-size: 0.85rem;
}

.recent__row {
  display: grid;
  grid-template-columns: 40px 1fr auto;
  align-items: start;
  gap: 8px;
  line-height: 1.4;
}

.recent__side {
  font-weight: 700;
}

.recent__result {
  text-align: right;
}

small {
  display: block;
  font-size: 0.75rem;
}
</style>
