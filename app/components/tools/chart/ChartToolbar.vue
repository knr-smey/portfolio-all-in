<script setup lang="ts">
// Bitcoin / Gold switch and the timeframe buttons (the less common ones are under "More").
import { markets, timeframes } from '~/data/tools/chart'

const { text, tr } = useChartLanguage()

const symbol = defineModel<string>('symbol', { required: true })
const timeframe = defineModel<string>('timeframe', { required: true })

const main = timeframes.filter((t) => t.main)
</script>

<template>
  <div class="toolbar">
    <fieldset class="group">
      <legend class="visually-hidden">{{ text.marketLabel }}</legend>
      <label v-for="m in markets" :key="m.symbol" class="option">
        <input v-model="symbol" type="radio" name="chart-market" :value="m.symbol" class="visually-hidden" />
        {{ m.symbol === 'XAUUSD' ? tr('Gold', 'មាស') : m.label }}
      </label>
    </fieldset>

    <fieldset class="group">
      <legend class="visually-hidden">{{ text.timeframeLabel }}</legend>
      <label v-for="t in main" :key="t.value" class="option option--short">
        <input v-model="timeframe" type="radio" name="chart-timeframe" :value="t.value" :aria-label="t.label" class="visually-hidden" />
        {{ t.value }}
      </label>
      <ChartMoreTimes v-model="timeframe" />
    </fieldset>
  </div>
</template>

<style scoped>
.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 20px;
}

.group {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.option {
  position: relative;
  display: inline-flex;
  align-items: center;
  min-height: 36px;
  padding: 6px 14px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: transparent;
  color: var(--muted);
  font-size: 0.875rem;
  font-weight: 600;
}

.option--short {
  padding-inline: 11px;
  font-family: var(--font-mono);
  font-size: 0.8rem;
}

.option:hover {
  border-color: var(--muted);
}

.option:has(input:checked) {
  border-color: var(--accent);
  color: var(--accent);
}

.option:has(input:focus-visible) {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

/* Phones: all timeframes on one row */
@media (max-width: 480px) {
  .group {
    gap: 4px;
  }

  .option--short {
    padding-inline: 8px;
    font-size: 0.75rem;
  }
}
</style>
