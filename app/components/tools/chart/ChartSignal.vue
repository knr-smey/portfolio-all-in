<script setup lang="ts">
import { chartTargets } from '~/utils/chartTargets'
// What the strategy says now, the lot size calculator, and the latest signals.
import type { ChartData, StructureSignal } from '~/types/chart'
import type { Fact } from './ChartFacts.vue'

const props = defineProps<{ data: ChartData; gapPlan?: StructureSignal | null; touch?: 'SL' | 'TP'; price: number | null; unitsPerLot: number }>()
const { language, tr, word, text: chartText } = useChartLanguage()
const text = computed(() => chartText.value.signal)

const status = computed(() => {
  const current = props.data.status
  if (language.value !== 'km') return current
  return {
    title: current.title_km || current.title,
    lines: current.lines_km ?? current.lines,
  }
})
const useGap = ref(false)
watch(() => props.gapPlan?.time, () => { useGap.value = false })
const open = computed(() => (props.data.signal?.active ? props.data.signal : null))

const facts = computed<Fact[]>(() => {
  const { signal, metrics } = props.data
  const market: Fact[] = [
    { label: text.value.trend, value: word(metrics.trend), color: { UP: 'is-up', DOWN: 'is-down', FLAT: '' }[metrics.trend] },
    { label: 'RSI 14', value: formatNumber(metrics.rsi) },
    { label: text.value.atr, value: formatNumber(metrics.atr) },
    { label: text.value.lastClosed, value: metrics.last_closed },
  ]
  const checks = metrics.confirmation
  if (checks) {
    const trend = (n: number) => n === 1 ? word('UP') : n === -1 ? word('DOWN') : '—'
    market.push(
      { label: '15m / 1h · EMA 20/50', value: [checks.m15, checks.h1].map(trend).join(' / ') },
      { label: tr('Volume vs prior 20', 'បរិមាណធៀបនឹង ២០ ទៀនមុន'), value: checks.volume == null ? '—' : formatNumber(checks.volume) + '×' },
    )
  }
  if (!signal) return market
  if (signal.active) {
    const gain = ((props.price ?? metrics.price) - signal.entry) * (signal.side === 'BUY' ? 1 : -1)
    return [
      { label: text.value.entry, value: formatNumber(signal.entry) },
      { label: text.value.stopLoss, value: formatNumber(signal.sl), color: 'is-down' },
      ...(!props.touch && signal.tp != null ? chartTargets(signal.entry, signal.tp).map(t => ({
        label: t.name + tr(' · guide', ' · សម្រាប់មើល'), value: formatNumber(t.price), color: 'is-up',
      })) : []),
      { label: tr('Final TP', 'TP ចុងក្រោយ'), value: formatNumber(signal.tp), color: 'is-up' },
      { label: text.value.nowVsEntry, value: formatSigned(gain), color: gainClass(gain) },
      ...market,
    ]
  }
  return [
    ...market,
    { label: text.value.lastTrade, value: `${signal.side} ${signal.time}` },
    { label: text.value.closedBy, value: signal.reason ? text.value.outcome[signal.reason] : '—' },
    { label: text.value.result, value: `${formatSigned(signal.r)}R`, color: gainClass(signal.r) },
  ]
})

// An open trade has its own stop; otherwise use the strategy's rule: 1.5 × ATR
const stopDistance = computed(() =>
  useGap.value && props.gapPlan ? Math.abs(props.gapPlan.entry - props.gapPlan.stop) :
  open.value?.sl ? Math.abs(open.value.entry - open.value.sl) : (props.data.metrics.atr ?? 0) * 1.5,
)
</script>

<template>
  <div class="grid">
    <slot />
    <ChartPanel :title="tr('EMA strategy', 'យុទ្ធសាស្ត្រ EMA') + ' · ' + text.now" :note="touch ? text.pending : open ? text.openTrade : undefined">
      <div v-if="touch" role="status">
        <p class="status" :class="touch === 'SL' ? 'is-down' : 'is-up'">{{ text.touched[touch] }}</p>
        <p class="muted">{{ text.checking }}</p>
      </div>
      <div v-else>
        <p class="status" :class="{ 'is-up': open?.side === 'BUY', 'is-down': open?.side === 'SELL' }">{{ status.title }}</p>
        <p v-for="line in status.lines" :key="line" class="muted">{{ line }}</p>
      </div>
      <ChartFacts :facts="facts" />
    </ChartPanel>

    <ChartLotSize :btc-cost="data.metrics.btcCost" :stop-distance="stopDistance" :units-per-lot="unitsPerLot">
      <label v-if="gapPlan" class="muted">
        {{ tr('Stop distance source', 'គិតគម្លាត SL តាម') }}
        <select v-model="useGap" class="input">
          <option :value="false">{{ open ? 'EMA' : '1.5 × ATR' }}</option>
          <option :value="true">FVG {{ gapPlan.side }}</option>
        </select>
      </label>
      <small v-else class="muted">{{ tr('Stop distance source', 'គិតគម្លាត SL តាម') }} · {{ open ? 'EMA' : '1.5 × ATR' }}</small>
    </ChartLotSize>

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
