<script setup lang="ts">
import type { TradeSummary } from '~/types/tradeLearn'

const props = defineProps<{ summary: TradeSummary }>()
const { text } = useTradeLearn()

const percent = (value: number) => `${formatSigned(value, 1)}%`
const stats = computed(() => {
  const s = props.summary
  const names = text.results.stats
  return [
    { label: names.returnPct, value: percent(s.returnPct), gain: s.returnPct },
    { label: names.hold, value: percent(s.holdReturnPct), gain: s.holdReturnPct },
    { label: names.drawdown, value: `−${formatNumber(s.drawdownPct, 1)}%` },
    ...(s.holdDrawdownPct == null ? [] : [{ label: names.holdDrawdown, value: `−${formatNumber(s.holdDrawdownPct, 1)}%` }]),
    { label: names.trades, value: String(s.trades) },
    { label: names.wins, value: String(s.wins) },
    { label: names.losses, value: String(s.losses) },
    { label: names.winRate, value: s.winRate == null ? '—' : `${formatNumber(s.winRate, 1)}%` },
  ]
})
</script>

<template>
  <dl class="stats">
    <div v-for="stat in stats" :key="stat.label">
      <dt>{{ stat.label }}</dt>
      <dd :class="gainClass(stat.gain)">{{ stat.value }}</dd>
    </div>
  </dl>
</template>

<style scoped>
.stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
  gap: 20px 16px;
}

.stats div {
  display: grid;
  align-content: space-between;
  gap: 4px;
}

dt {
  color: var(--muted);
  font-size: 0.8rem;
  line-height: 1.4;
}

dd {
  font-family: var(--font-mono);
  font-size: 1.15rem;
  font-weight: 500;
}

.is-up {
  color: var(--success);
}

.is-down {
  color: var(--danger);
}
</style>
