<script setup lang="ts">
// Full-screen chart app: sidebar (bottom menu on phones), top bar, and the open view.
import type { ChartView } from '~/data/tools/chart'
import { markets } from '~/data/tools/chart'

const { text, language } = useChartLanguage()
const languageKey = 'chart-language'
onMounted(() => {
  try {
    if (localStorage.getItem(languageKey) === 'km') language.value = 'km'
  } catch { /* Storage may be disabled. */ }
})
function toggleLanguage() {
  language.value = language.value === 'en' ? 'km' : 'en'
  try { localStorage.setItem(languageKey, language.value) } catch { /* Keep the session choice. */ }
}

const showStructure = ref(true)
const chart = useMarketChart()
const { symbol, timeframe, data, bar, price, touch, live, liveFailed, loading, failed, analysis, analysisLoading, analysisFailed } = chart

const structure = computed(() => data.value?.chart.marketStructure)
const structureTouch = shallowRef<ChartTouch | null>(null)
watch([() => data.value?.chart.marketStructure?.plan, bar, symbol, timeframe], ([plan, candle, currentSymbol, currentFrame], old) => {
  if (currentSymbol !== old[2] || currentFrame !== old[3]) structureTouch.value = null
  const trade = plan ? {
    side: plan.side, t1: plan.time, t2: null, entry: plan.entry, sl: plan.stop, tp: plan.target,
    exit: null, reason: 'OPEN' as const, r: null,
  } : undefined
  structureTouch.value = chartTouch(structureTouch.value, trade, data.value?.candle_seconds ?? 0, candle)
}, { immediate: true })

// The open view is in the link (?view=analysis), so Back works and it can be shared
const route = useRoute()
const view = computed<ChartView>(() => {
  const asked = String(route.query.view ?? '')
  return asked in text.value.views ? (asked as ChartView) : 'chart'
})
// Also true in the ready-made page, before the browser has asked for anything
const waiting = computed(() => !data.value && (loading.value || !failed.value))
const market = computed(() => markets.find((m) => m.symbol === symbol.value)!)

const status = computed(() => {
  if (liveFailed.value) return { label: text.value.offline, color: 'is-down' }
  if (!live.value) return { label: text.value.connecting, color: '' }
  const minutes = live.value.delay_min
  if (minutes > 30) return { label: text.value.closed, color: 'is-warm' }
  return { label: minutes < 1 ? text.value.live : text.value.delayed(Math.round(minutes)), color: 'is-up' }
})

// The analysis downloads several markets, so it only loads while it is open
onMounted(() => {
  watch([view, symbol, data], () => view.value === 'analysis' && chart.loadAnalysis(), { immediate: true })
})

function openTimeframe(value: string) {
  timeframe.value = value
  navigateTo({ query: { ...route.query, timeframe: value, view: undefined } })
}
</script>

<template>
  <div class="chart-tool" :lang="language">
    <ChartSidebar :view="view" />

    <div class="main">
      <header class="top">
        <ChartQuote :data="data" :price="price" :status="status" :loading="waiting" />
        <ChartToolbar v-model:symbol="symbol" v-model:timeframe="timeframe" />
        <button type="button" class="language" :lang="language === 'en' ? 'km' : 'en'" @click="toggleLanguage">
          {{ language === 'en' ? 'ភាសាខ្មែរ' : 'English' }}
        </button>
      </header>

      <div v-if="failed" class="notice" role="alert">
        <p>{{ text.error }}</p>
        <button type="button" class="btn btn--small" :disabled="loading" @click="chart.load">{{ text.retry }}</button>
      </div>

      <main id="main" class="view" :class="{ 'view--chart': view === 'chart' }">
        <h1 :class="view === 'chart' ? 'visually-hidden' : 'view__title'">{{ text.views[view] }}</h1>

        <template v-if="view === 'chart'">
          <PriceChart :ema-touch="touch?.reason" v-model:structure="showStructure" :structure-touch="structureTouch?.reason" :data="data" :bar="bar" :loading="loading || waiting" :label="text.chartLabel(market.label)" />
          <aside class="side" :aria-label="text.sideLabel">
            <ChartSignal v-if="data" :touch="touch?.reason" :data="data" :price="price" :units-per-lot="market.unitsPerLot"
              :gap-plan="structureTouch ? null : structure?.plan">
              <ChartStructureSignal v-if="structure" :market="structure" :touch="structureTouch?.reason" :closed="data.metrics.last_closed" />
            </ChartSignal>
            <ChartSignalSkeleton v-else-if="waiting" />
          </aside>
        </template>
        <ChartAnalysis
          v-else-if="view === 'analysis'"
          :analysis="analysis"
          :loading="analysisLoading"
          :failed="analysisFailed"
          @timeframe="openTimeframe"
        />
        <template v-else-if="view === 'backtest'">
          <ChartBacktest v-if="data" :backtest="data.backtest" />
          <p v-else-if="loading" class="muted" role="status">{{ text.loading }}</p>
        </template>
        <ChartRules v-else />

        <!-- Required by the chart library's licence: keep it while the logo is hidden -->
        <p v-if="view === 'rules'" class="credit">
          {{ text.credit.before }} <a :href="text.credit.url" target="_blank" rel="noopener noreferrer">{{ text.credit.name }}</a>. {{ text.credit.copyright }}
        </p>
      </main>
    </div>
  </div>
</template>

<style scoped>
.chart-tool {
  display: flex;
  height: 100dvh;
  overflow: hidden;
}

.language {
  margin-left: auto;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  padding: 6px 14px;
  color: var(--accent);
  background: var(--surface);
  min-height: 36px;
  cursor: pointer;
}
.language:lang(km), .chart-tool:lang(km) {
  font-family: Manrope, "Noto Sans Khmer", "Khmer Sangam MN", sans-serif;
  line-height: 1.65;
}
.chart-tool:lang(km) :deep(h2) { line-height: 1.65; }

.main {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
}

.top {
  display: flex;
  flex-shrink: 0;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 20px;
  min-height: 64px;
  padding: 10px 20px;
  border-bottom: 1px solid var(--line);
}

.notice {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 16px;
  padding: 10px 20px;
  border-bottom: 1px solid var(--danger);
  font-size: 0.9rem;
}

.view {
  display: grid;
  flex: 1;
  grid-template-columns: minmax(0, 1fr);
  align-content: start;
  gap: 16px;
  min-height: 0;
  padding: 24px 20px 32px;
  overflow-y: auto;
}

.view__title {
  font-size: 1.4rem;
}

/* The chart fills the screen, with the signal panel beside it */
.view--chart {
  grid-template-rows: minmax(0, 1fr);
  grid-template-columns: minmax(0, 1fr) 320px;
  align-content: stretch;
  gap: 0;
  padding: 0;
  overflow: hidden;
}

.side {
  overflow-y: auto;
  border-left: 1px solid var(--line);
}

/* In the side panel the cards are flat blocks with a line between them */
.side :deep(.panel) {
  border-width: 0 0 1px;
  border-radius: 0;
  background: none;
}

.side :deep(.grid) {
  gap: 0;
}

.credit {
  color: var(--muted);
  font-size: 0.75rem;
}

@media (max-width: 1023px) {
  .view--chart {
    display: block;
    overflow-y: auto;
  }

  .side {
    overflow: visible;
    border-left: 0;
    border-top: 1px solid var(--line);
  }
}

/* Phones: the menu moves to the bottom */
@media (max-width: 767px) {
  .chart-tool {
    flex-direction: column-reverse;
  }

  .main {
    min-height: 0;
  }

  .top {
    padding: 10px 16px;
  }

  .view:not(.view--chart) {
    padding-inline: 16px;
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
