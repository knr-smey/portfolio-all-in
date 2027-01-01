<script setup lang="ts">
// Analysis tab: rating, timeframes, key levels, statistics, seasons and related markets.
import type { ChartAnalysis } from '~/types/chart'
import type { Fact } from './ChartFacts.vue'

const props = defineProps<{ analysis: ChartAnalysis | null; loading: boolean; failed: boolean }>()
defineEmits<{ timeframe: [value: string] }>()
const { text: chartText, word } = useChartLanguage()
const text = computed(() => chartText.value.analysis)

const percent = (value: number | null, digits = 2) => (value == null ? '—' : `${formatSigned(value, digits)}%`)

const facts = computed<Fact[]>(() => {
  const s = props.analysis?.stats
  if (!s) return []
  return [
    ...s.returns.map((r) => ({ label: word(r.period), value: percent(r.change_pct), color: gainClass(r.change_pct) })),
    { label: text.value.volatility, value: `${formatNumber(s.volatility_20d, 1)}% ${word(s.volatility_state)}` },
    { label: text.value.volatilityYear, value: `${formatNumber(s.volatility_1y, 1)}%` },
    { label: text.value.dailyAtr, value: `$${formatNumber(s.atr_14)}` },
    { label: text.value.dayRange, value: `$${formatNumber(s.avg_range_20d)}` },
    { label: text.value.best, value: `${percent(s.best_day.change_pct)} ${s.best_day.date}` },
    { label: text.value.worst, value: `${percent(s.worst_day.change_pct)} ${s.worst_day.date}` },
  ]
})
</script>

<template>
  <p v-if="failed && !analysis" class="error" role="alert">{{ text.error }}</p>
  <p v-else-if="!analysis" class="muted" role="status">{{ text.loading }}</p>
  <div v-else class="analysis">
    <p class="muted wide">
      {{ text.updated(analysis.updated, analysis.tz) }}
      <span v-if="analysis.errors.length">· {{ text.partial }}</span>
    </p>
    <ChartRating v-if="analysis.rating" :rating="analysis.rating" />
    <ChartLevels
      v-if="analysis.levels"
      :levels="analysis.levels"
      :price="analysis.timeframes[0]?.price ?? null"
    />
    <ChartTimeframes
      v-if="analysis.timeframes.length"
      :rows="analysis.timeframes"
      :bias="analysis.bias"
      @select="$emit('timeframe', $event)"
    />
    <ChartPanel v-if="facts.length" :title="text.stats"><ChartFacts :facts="facts" /></ChartPanel>
    <ChartSeasons v-if="analysis.stats" :seasons="analysis.stats.seasonality" class="wide" />
    <ChartMarkets v-if="analysis.markets.length" :markets="analysis.markets" class="wide" />
  </div>
</template>

<style scoped>
.analysis {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 400px), 1fr));
  gap: 16px;
}

.wide {
  grid-column: 1 / -1;
}

.muted {
  font-size: 0.9rem;
}
</style>
