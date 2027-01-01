<script setup lang="ts">
// Average return per calendar month (bars around zero) and per weekday.
import type { Seasonality } from '~/types/chart'

const props = defineProps<{ seasons: Seasonality }>()
const { text: chartText, word } = useChartLanguage()
const text = computed(() => chartText.value.analysis)

const bars = computed(() => {
  const values = props.seasons.months.map((m) => m.avg ?? 0)
  const max = Math.max(0, ...values)
  const span = max - Math.min(0, ...values) || 1
  return props.seasons.months.map((month, i) => ({
    ...month,
    now: month.name === props.seasons.current_month,
    top: ((max - Math.max(0, values[i]!)) / span) * 100,
    height: (Math.abs(values[i]!) / span) * 100,
  }))
})
</script>

<template>
  <ChartPanel :title="text.seasons" :note="seasons.from && seasons.to ? text.seasonYears(seasons.from, seasons.to) : undefined">
    <ul class="months">
      <li v-for="bar in bars" :key="bar.name" :class="{ now: bar.now }" :title="bar.up_pct == null ? undefined : text.seasonDetail(bar.up_pct, bar.years)">
        <span class="plot" aria-hidden="true">
          <span class="bar" :class="(bar.avg ?? 0) < 0 ? 'bar--down' : 'bar--up'" :style="{ top: `${bar.top}%`, height: `${bar.height}%` }" />
        </span>
        <span class="name">{{ word(bar.name) }}</span>
        <span class="value" :class="gainClass(bar.avg)">{{ formatSigned(bar.avg, 1) }}%</span>
      </li>
    </ul>
    <h3 class="eyebrow">{{ text.weekdays }}</h3>
    <ul class="weekdays">
      <li v-for="day in seasons.weekdays" :key="day.name">
        <span class="muted">{{ word(day.name) }}</span>
        <span class="value" :class="gainClass(day.avg)">{{ formatSigned(day.avg) }}%</span>
      </li>
    </ul>
  </ChartPanel>
</template>

<style scoped>
ul {
  padding: 0;
  list-style: none;
  font-size: 0.8rem;
  text-align: center;
}

.months {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 6px;
}

.months li {
  display: grid;
  justify-items: center;
}

.plot {
  position: relative;
  width: 100%;
  max-width: 36px;
  height: 130px;
  margin-bottom: 8px;
}

.bar {
  position: absolute;
  left: 0;
  width: 100%;
  min-height: 1px;
  border-radius: 3px;
  opacity: 0.75;
}

.bar--up { background: var(--success); }
.bar--down { background: var(--danger); }

.now .bar { opacity: 1; }
.now .name { font-weight: 800; }

.name {
  color: var(--muted);
}

.now .name {
  color: var(--fg);
}

.value {
  font-family: var(--font-mono);
  font-size: 0.72rem;
}

.weekdays {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 24px;
}

.weekdays li {
  display: grid;
}

/* Phones: two rows of six months, so every value stays readable */
@media (max-width: 719px) {
  .months {
    grid-template-columns: repeat(6, minmax(0, 1fr));
    row-gap: 20px;
  }

  .plot {
    height: 90px;
  }
}
</style>
