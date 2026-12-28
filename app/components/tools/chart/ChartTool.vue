<script setup lang="ts">
// Live Bitcoin / gold chart: toolbar and chart on top, then tabs with the signal, analysis and backtest.
import type { ChartTab } from '~/data/tools/chart'
import { chartText as text, markets } from '~/data/tools/chart'

const chart = useMarketChart()
const { symbol, timeframe, data, bar, price, live, liveFailed, loading, failed, analysis, analysisLoading, analysisFailed } = chart

const tab = ref<ChartTab>('signal')
const market = computed(() => markets.find((m) => m.symbol === symbol.value)!)

// The analysis downloads several markets, so it only loads while its tab is open
watch([tab, symbol, data], () => {
  if (tab.value === 'analysis') chart.loadAnalysis()
})
</script>

<template>
  <div class="chart-tool">
    <ChartToolbar v-model:symbol="symbol" v-model:timeframe="timeframe" />
    <ChartQuote :data="data" :price="price" :live="live" :live-failed="liveFailed" />

    <div v-if="failed" class="notice" role="alert">
      <p>{{ text.error }}</p>
      <button type="button" class="btn btn--small" :disabled="loading" @click="chart.load">{{ text.retry }}</button>
    </div>

    <PriceChart :data="data" :bar="bar" :loading="loading" :label="text.chartLabel(market.label)" />
    <p class="disclaimer">{{ text.disclaimer }}</p>

    <fieldset class="tabs">
      <legend class="visually-hidden">{{ text.tabsLabel }}</legend>
      <label v-for="(label, key) in text.tabs" :key="key" class="tab">
        <input v-model="tab" type="radio" name="chart-tab" :value="key" class="visually-hidden" />
        {{ label }}
      </label>
    </fieldset>

    <ChartRules v-if="tab === 'rules'" />
    <ChartAnalysis
      v-else-if="tab === 'analysis'"
      :analysis="analysis"
      :loading="analysisLoading"
      :failed="analysisFailed"
      @timeframe="timeframe = $event"
    />
    <template v-else-if="data">
      <ChartSignal v-if="tab === 'signal'" :data="data" :price="price" :units-per-lot="market.unitsPerLot" />
      <ChartBacktest v-else :backtest="data.backtest" />
    </template>
  </div>
</template>

<style scoped>
.chart-tool {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
}

.notice {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 18px;
  border: 1px solid var(--danger);
  border-radius: var(--radius-sm);
}

.disclaimer {
  color: var(--warm);
  font-size: 0.85rem;
}

.tabs {
  display: flex;
  justify-self: start;
  max-width: 100%;
  min-width: 0;
  margin: 12px 0 0;
  padding: 4px;
  overflow-x: auto;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface-2);
  scrollbar-width: none;
}

.tab {
  position: relative;
  padding: 8px 16px;
  border-radius: var(--radius-pill);
  color: var(--muted);
  font-size: 0.9rem;
  font-weight: 600;
  white-space: nowrap;
}

.tab:has(input:checked) {
  background: var(--accent);
  color: var(--bg);
}

.tab:has(input:focus-visible) {
  outline: 2px solid var(--accent);
  outline-offset: -4px;
}

@media (max-width: 480px) {
  .tab {
    padding-inline: 11px;
    font-size: 0.82rem;
  }
}
</style>

<!-- Shared by every part of the chart tool: gain / loss colours -->
<style>
.chart-tool .is-up {
  color: var(--success);
}

.chart-tool .is-down {
  color: var(--danger);
}

.chart-tool .is-warm {
  color: var(--warm);
}
</style>
