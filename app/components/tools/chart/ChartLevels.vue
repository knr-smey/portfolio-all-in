<script setup lang="ts">
// Pivot levels with the price slotted in, nearby support / resistance, and the 1-year range.
import type { ChartAnalysis } from '~/types/chart'

const props = defineProps<{ levels: NonNullable<ChartAnalysis['levels']>; price: number | null }>()
const { text: chartText } = useChartLanguage()
const text = computed(() => chartText.value.analysis)

const ladder = computed(() => {
  const rows = ['R3', 'R2', 'R1', 'P', 'S1', 'S2', 'S3'].map((name) => ({ name, value: props.levels.pivots[name] ?? 0, now: false }))
  if (props.price != null) rows.push({ name: text.value.priceNow, value: props.price, now: true })
  return rows.sort((a, b) => b.value - a.value)
})
const sides = computed(() => [
  { name: text.value.resistance, list: props.levels.resistance, color: 'is-down' },
  { name: text.value.support, list: props.levels.support, color: 'is-up' },
])
</script>

<template>
  <ChartPanel :title="text.levels" :note="text.pivotFrom(levels.pivot_from)">
    <ul class="ladder">
      <li v-for="row in ladder" :key="row.name" :class="{ now: row.now }">
        <span>{{ row.name }}</span><span class="mono">{{ formatNumber(row.value) }}</span>
      </li>
    </ul>
    <div class="sides">
      <div v-for="side in sides" :key="side.name">
        <h3 class="eyebrow">{{ side.name }}</h3>
        <p v-if="!side.list.length" class="muted">{{ text.noLevels }}</p>
        <p v-for="level in side.list" :key="level.price">
          <span class="mono" :class="side.color">{{ formatNumber(level.price) }}</span>
          <span class="muted touches">{{ text.touches(level.touches) }}</span>
        </p>
      </div>
    </div>
    <div>
      <h3 class="eyebrow">{{ text.yearRange }}</h3>
      <div class="range" aria-hidden="true"><span :style="{ left: `${levels.range_pos}%` }" /></div>
      <p class="ends mono"><span>{{ formatNumber(levels.low_52w) }}</span><span>{{ formatNumber(levels.high_52w) }}</span></p>
    </div>
  </ChartPanel>
</template>

<style scoped>
.ladder {
  display: grid;
  gap: 2px;
  padding: 0;
  list-style: none;
  font-size: 0.85rem;
}

.ladder li {
  display: flex;
  justify-content: space-between;
  padding: 4px 10px;
  border-radius: 8px;
}

.ladder .now {
  background: var(--surface-2);
  color: var(--accent);
  font-weight: 700;
}

.sides {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  font-size: 0.82rem;
}

.mono {
  font-family: var(--font-mono);
}

.touches {
  margin-left: 8px;
}

.range {
  position: relative;
  height: 6px;
  margin-block: 12px 8px;
  border-radius: var(--radius-pill);
  background: var(--line);
}

.range span {
  position: absolute;
  top: -4px;
  width: 4px;
  height: 14px;
  margin-left: -2px;
  border-radius: 2px;
  background: var(--accent);
}

.ends {
  display: flex;
  justify-content: space-between;
  font-size: 0.8rem;
}
</style>
