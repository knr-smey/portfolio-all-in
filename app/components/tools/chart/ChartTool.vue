<script setup lang="ts">
// Full-screen chart app: sidebar (bottom menu on phones), top bar, and the open view.
import type { ChartView } from '~/data/tools/chart'
import { markets } from '~/data/tools/chart'

const { text, language, word, tr } = useChartLanguage()
const widthKey = 'chart-panel-width'
const preferredWidth = ref<number>()
const panelMax = ref(540)
const panelWidth = computed(() => Math.min(panelMax.value, preferredWidth.value ?? (language.value === 'km' ? 380 : 320)))
const chartView = ref<HTMLElement>()
let observer: ResizeObserver | undefined
let drag: { id: number; x: number; width: number } | undefined

onMounted(() => {
  try {
    const saved = Number(localStorage.getItem(widthKey))
    if (saved >= 300 && saved <= 540) preferredWidth.value = saved
  } catch { /* Storage may be disabled. */ }
  observer = new ResizeObserver(([entry]) => {
    if (entry) panelMax.value = Math.max(300, Math.min(540, Math.floor(entry.contentRect.width / 2)))
  })
  if (chartView.value) observer.observe(chartView.value)
})
onBeforeUnmount(() => observer?.disconnect())

function resizePanel(width: number, save = true) {
  preferredWidth.value = Math.round(Math.max(300, Math.min(width, panelMax.value)))
  if (save) {
    try { localStorage.setItem(widthKey, String(preferredWidth.value)) } catch { /* Session only. */ }
  }
}
function startDrag(event: PointerEvent) {
  if (event.button !== 0 || !event.isPrimary) return
  const handle = event.currentTarget as HTMLElement
  handle.setPointerCapture(event.pointerId)
  drag = { id: event.pointerId, x: event.clientX, width: panelWidth.value }
}
function moveDrag(event: PointerEvent) {
  if (drag?.id === event.pointerId) resizePanel(drag.width + drag.x - event.clientX, false)
}
function endDrag(event: PointerEvent) {
  if (drag?.id !== event.pointerId) return
  drag = undefined
  resizePanel(panelWidth.value)
}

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

const nowSeconds = ref(0)
let feedTimer: ReturnType<typeof setInterval>
onMounted(() => {
  const tick = () => { nowSeconds.value = Date.now() / 1000 }
  tick()
  feedTimer = setInterval(tick, 5000)
})
onBeforeUnmount(() => clearInterval(feedTimer))

const feedWarning = computed(() => {
  if (symbol.value !== 'BTCUSD' || !data.value) return ''
  const { btcSource, received, btcClosedAt } = data.value.metrics
  if (btcSource === 'yahoo' || live.value?.source === 'delayed') {
    return tr('Yahoo fallback · BTC prices may be delayed. Signals hidden until Binance recovers.',
      'កំពុងប្រើ Yahoo · តម្លៃ BTC អាចយឺត។ ផ្អាកបង្ហាញសញ្ញារហូតដល់ Binance ដំណើរការវិញ។')
  }
  if (failed.value || liveFailed.value || btcSource !== 'binance' || !received || !btcClosedAt
    || nowSeconds.value - received > 120 || nowSeconds.value - btcClosedAt > data.value.candle_seconds + 10
    || (live.value && (live.value.delay_min >= 1 || nowSeconds.value - live.value.time > 120))) {
    return tr('BTC data delayed or unavailable · Signals hidden until prices refresh.',
      'ទិន្នន័យ BTC យឺត ឬមិនអាចប្រើបាន។ ផ្អាកបង្ហាញសញ្ញារហូតដល់តម្លៃថ្មីមកដល់។')
  }
  return ''
})

const displayData = computed(() => {
  const d = data.value
  if (!d || !feedWarning.value) return d
  return { ...d, signal: null, chart: { ...d.chart, positions: [], marketStructure: null } }
})

const status = computed(() => {
  if (feedWarning.value) return { label: text.value.offline, color: 'is-down' }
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

      <div v-if="feedWarning" class="notice" role="alert">{{ feedWarning }}</div>
      <main id="main" ref="chartView" :style="{ '--panel-width': panelWidth + 'px' }" class="view" :class="{ 'view--chart': view === 'chart' }">
        <h1 :class="view === 'chart' ? 'visually-hidden' : 'view__title'">{{ text.views[view] }}</h1>

        <template v-if="view === 'chart'">
          <PriceChart :ema-touch="touch?.reason" v-model:structure="showStructure" :structure-touch="structureTouch?.reason" :data="displayData" :bar="feedWarning ? null : bar" :loading="loading || waiting" :label="text.chartLabel(word(market.label))" />
          <div class="panel-grip" role="separator" tabindex="0" aria-orientation="vertical"
            aria-controls="signal-panel" :aria-valuemin="300" :aria-valuemax="panelMax" :aria-valuenow="panelWidth"
            :aria-label="language === 'km' ? 'កែទទឹងផ្ទាំងសញ្ញា' : 'Resize signal panel'"
            :title="language === 'km' ? 'អូសដើម្បីកែទទឹងផ្ទាំង' : 'Drag to resize panel'"
            @pointerdown="startDrag" @pointermove="moveDrag" @lostpointercapture="endDrag"
            @keydown.left.prevent="resizePanel(panelWidth + 16)" @keydown.right.prevent="resizePanel(panelWidth - 16)"
            @keydown.home.prevent="resizePanel(300)" @keydown.end.prevent="resizePanel(panelMax)" />
          <aside id="signal-panel" class="side" :aria-label="text.sideLabel">
            <p v-if="feedWarning" class="notice">{{ tr('Waiting for fresh Binance candles', 'រង់ចាំទៀនថ្មីពី Binance') }}</p>
            <ChartSignal v-else-if="data" :touch="touch?.reason" :data="data" :price="price" :units-per-lot="market.unitsPerLot"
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
  grid-template-columns: minmax(0, 1fr) 14px var(--panel-width);
  align-content: stretch;
  gap: 0;
  padding: 0;
  overflow: hidden;
}

.panel-grip {
  display: grid;
  place-items: center;
  cursor: col-resize;
  touch-action: none;
  user-select: none;
  background: linear-gradient(var(--line), var(--line)) center / 1px 100% no-repeat;
}

.panel-grip::before {
  content: '';
  width: 6px;
  height: 44px;
  border-radius: 6px;
  background: var(--muted);
}

.panel-grip:is(:hover, :active, :focus-visible)::before {
  background: var(--accent);
}

.side {
  overflow-y: auto;
  overflow-wrap: anywhere;
}

/* In the side panel the cards are flat blocks with a line between them */
.side :deep(.panel) {
  border-width: 0 0 1px;
  border-radius: 0;
  background: none;
}

.side :deep(.grid) {
  grid-template-columns: minmax(0, 1fr);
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

  .panel-grip { display: none; }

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
