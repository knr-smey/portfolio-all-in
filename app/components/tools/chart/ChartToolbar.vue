<script setup lang="ts">
// Bitcoin / Gold switch and the timeframe buttons (the less common ones are in a list).
import { chartText as text, markets, timeframes } from '~/data/tools/chart'

const symbol = defineModel<string>('symbol', { required: true })
const timeframe = defineModel<string>('timeframe', { required: true })

const main = timeframes.filter((t) => t.main)
const others = timeframes.filter((t) => !t.main)
const otherValue = computed({
  get: () => (others.some((t) => t.value === timeframe.value) ? timeframe.value : ''),
  set: (value) => {
    if (value) timeframe.value = value
  },
})
</script>

<template>
  <div class="toolbar">
    <fieldset class="group">
      <legend class="visually-hidden">{{ text.marketLabel }}</legend>
      <label v-for="m in markets" :key="m.symbol" class="option">
        <input v-model="symbol" type="radio" name="chart-market" :value="m.symbol" class="visually-hidden" />
        {{ m.label }}
      </label>
    </fieldset>

    <fieldset class="group">
      <legend class="visually-hidden">{{ text.timeframeLabel }}</legend>
      <label v-for="t in main" :key="t.value" class="option option--short">
        <input v-model="timeframe" type="radio" name="chart-timeframe" :value="t.value" :aria-label="t.label" class="visually-hidden" />
        {{ t.value }}
      </label>
      <select v-model="otherValue" class="more" :class="{ 'is-on': otherValue }" :aria-label="text.more">
        <option value="" disabled>{{ text.more }}</option>
        <option v-for="t in others" :key="t.value" :value="t.value">{{ t.label }}</option>
      </select>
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

.option,
.more {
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

.more {
  max-width: 110px;
}

.more option {
  background: var(--surface);
  color: var(--fg);
}

.option:hover,
.more:hover {
  border-color: var(--muted);
}

.option:has(input:checked),
.more.is-on {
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

  .more {
    max-width: 82px;
    padding-inline: 8px;
    font-size: 0.8rem;
  }
}
</style>
