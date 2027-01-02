<script setup lang="ts">
// Candles with moving averages, RSI below, and the strategy's trades drawn on top.
import type { IChartApi, ISeriesApi, SeriesMarker, LineData, Time, WhitespaceData } from 'lightweight-charts'
import type { Candle, ChartData, LinePoint } from '~/types/chart'
const { text, tr } = useChartLanguage()

const props = defineProps<{ emaTouch?: 'SL' | 'TP'; structureTouch?: 'SL' | 'TP'; data: ChartData | null; bar: Candle | null; loading: boolean; label: string }>()

const { theme } = useTheme()
const priceBox = ref<HTMLElement>()
const rsiBox = ref<HTMLElement>()
const showTrades = ref(true)
const showStructure = defineModel<boolean>('structure', { required: true })
const showProfile = ref(false)
const showIct = ref(false)
const ictRange = computed(() => {
  const chart = props.data?.chart
  const end = chart?.marketStructure?.asOf
  if (!chart || end == null) return
  const bars = chart.candles.filter(c => c.time <= end).slice(-50)
  const first = bars[0], last = bars.at(-1)
  if (!first || !last || bars.length < 50 || last.time !== end) return
  if (bars.some(c => ![c.high, c.low, c.close].every(Number.isFinite))) return
  const high = Math.max(...bars.map(c => c.high))
  const low = Math.min(...bars.map(c => c.low))
  if (high <= low) return
  const mid = (high + low) / 2
  const zone = last.close > mid ? 'Premium' : last.close < mid ? 'Discount' : 'Equilibrium'
  return { time: first.time, high, low, mid, zone }
})
const market = computed(() => showStructure.value ? props.data?.chart.marketStructure : null)
const plan = computed(() => market.value?.plan)
const hasVolume = computed(() => props.data?.chart.candles.some(c => (c.volume ?? 0) > 0))
const layers = reactive({ levels: true, zones: true, trends: true, patterns: true, events: true })
const structure = computed(() => market.value ? null : props.data?.chart.structure)
const outline = computed(() => layers.patterns ? structure.value?.outline : null)
const patterns = computed(() => !market.value && layers.patterns ? props.data?.chart.patterns : undefined)

type Line = ISeriesApi<'Line'>
let priceChart: IChartApi | undefined
let rsiChart: IChartApi | undefined
let series: { candles: ISeriesApi<'Candlestick'>; fast: Line; slow: Line; long: Line; rsi: Line; pattern: Line; neckline: Line } | undefined
let colors: ChartColors
let candles = new Map<number, Candle>()
let shownKey = '' // market + candle size on screen: a new one resets the zoom
let trades: TradesPrimitive | undefined
let removed = false
let syncing = false // true while one chart is moving the other

const { autoFit, setAutoFit, zoom, move, reset, stop, onPress, onDrag, onRelease } = useChartZoom(
  () => priceChart, () => props.data?.chart.candles.length ?? 0, homeRange,
)

/** The zoom a chart opens with: the newest candles, with room on the right for a plan or the volume. */
function homeRange() {
  const count = props.data?.chart.candles.length ?? 0
  const visible = window.innerWidth < 720 ? 60 : 140
  const space = (market.value || props.data?.signal?.active ? .22 : .04) + (showProfile.value && hasVolume.value ? .17 : 0)
  return { from: count - visible, to: count + Math.round(visible * space / (1 - space)) }
}

// Our times are plain numbers; the chart library wants its own branded type
const points = (line: LinePoint[]) => line as unknown as (LineData<Time> | WhitespaceData<Time>)[]

function redraw() {
  const data = !market.value && showTrades.value ? props.data : null
  const open = data?.chart.positions.at(-1)
  const projection = market.value
    ? (props.structureTouch ? null : plan.value)
    : open && open.t2 === null && !props.emaTouch
      ? { time: open.t1, entry: open.entry, stop: open.sl, target: open.tp, side: open.side }
      : null
  trades?.update({
    data, projection, candles, colors, layers,
    structure: structure.value, market: market.value,
    ict: showIct.value ? ictRange.value : undefined,
    profile: showProfile.value && hasVolume.value ? props.data?.chart.candles : undefined,
  })
}

function drawPatterns() {
  if (!series) return
  const { shape, formation } = patterns.value ?? {}
  const path = formation?.points ?? []
  series.pattern.setData(points(path))
  series.neckline.setData(points(formation
    ? [path[0]!, path[path.length - 1]!].map(({ time }) => ({ time, value: formation.level }))
    : []))
  for (const line of [series.fast, series.slow, series.long]) line.applyOptions({ visible: !market.value })
  const markers: SeriesMarker<Time>[] = []
  for (const signal of market.value?.signals ?? []) {
    const buy = signal.side === 'BUY'
    markers.push({
      time: signal.time as Time, position: buy ? 'belowBar' : 'aboveBar',
      shape: buy ? 'arrowUp' : 'arrowDown', color: buy ? colors.up : colors.down,
      text: 'FVG ' + signal.side + ' ' + formatNumber(signal.entry),
    })
  }
  if (shape) markers.push({
    time: shape.time as Time, position: 'aboveBar', shape: 'circle', color: colors.warm, text: shape.name,
  })
  if (formation && path.length) markers.push({
    time: path.at(-1)!.time as Time, position: 'aboveBar', shape: 'circle', color: colors.accent, text: formation.name,
  })
  if (outline.value) markers.push({
    time: outline.value.lines[0]![0]!.time as Time, position: 'aboveBar', shape: 'circle',
    color: colors.warm, text: outline.value.name,
  })
  if (layers.events) {
    for (const event of structure.value?.events ?? []) markers.push({
      time: event.time as Time, position: event.up ? 'belowBar' : 'aboveBar',
      shape: event.up ? 'arrowUp' : 'arrowDown', color: event.up ? colors.up : colors.down, text: event.name,
    })
  }
  series.candles.setMarkers(markers.sort((a, b) => Number(a.time) - Number(b.time)))
}

function applyColors() {
  if (!priceChart || !rsiChart || !series) return
  colors = readChartColors()
  const grid = withAlpha(colors.line, 0.4)
  const options = {
    layout: { background: { color: colors.bg }, textColor: colors.muted },
    grid: { vertLines: { color: grid }, horzLines: { color: grid } },
    rightPriceScale: { borderColor: colors.line },
    timeScale: { borderColor: colors.line },
  }
  priceChart.applyOptions(options)
  rsiChart.applyOptions(options)
  series.candles.applyOptions({ upColor: colors.up, downColor: colors.down, wickUpColor: colors.up, wickDownColor: colors.down })
  series.fast.applyOptions({ color: colors.warm })
  series.slow.applyOptions({ color: colors.accent })
  series.long.applyOptions({ color: colors.fg })
  series.pattern.applyOptions({ color: colors.accent })
  series.neckline.applyOptions({ color: colors.warm })
  drawPatterns()
  series.rsi.applyOptions({ color: colors.accent })
  redraw()
}

function showData() {
  if (!priceChart || !series) return
  const chart = props.data?.chart
  syncing = true // filling one chart must not move the other
  series.candles.setData((chart?.candles ?? []) as unknown as Parameters<typeof series.candles.setData>[0])
  series.fast.setData(points(chart?.ema_fast ?? []))
  series.slow.setData(points(chart?.ema_slow ?? []))
  series.long.setData(points(chart?.ema_long ?? []))
  drawPatterns()
  series.rsi.setData(points(chart?.rsi ?? []))
  syncing = false
  candles = new Map(chart?.candles.map((c) => [c.time, c]))

  const key = props.data ? `${props.data.symbol} ${props.data.candle_seconds}` : ''
  if (chart && key !== shownKey) {
    const range = homeRange()
    stop()
    setAutoFit(true)
    syncing = true
    priceChart.timeScale().setVisibleLogicalRange(range)
    rsiChart?.timeScale().setVisibleLogicalRange(range)
    syncing = false
  }
  shownKey = key
  showBar()
  redraw()
}

function showBar() {
  if (!series || !props.data || !props.bar) return
  series.candles.update(props.bar as unknown as Parameters<typeof series.candles.update>[0])
}

onMounted(async () => {
  const { createChart, CrosshairMode, LineStyle } = await import('lightweight-charts')
  if (removed || !priceBox.value || !rsiBox.value) return

  const options = {
    autoSize: true,
    // No logo on the chart: the credit the library's licence asks for is on the How it works page (ChartTool.vue)
    layout: { fontFamily: 'Manrope, system-ui, sans-serif', fontSize: 11, attributionLogo: false },
    rightPriceScale: { minimumWidth: 68 },
    timeScale: { timeVisible: true, secondsVisible: false },
    crosshair: { mode: CrosshairMode.Normal },
    // On phones, moving a finger up and down scrolls the page, not the chart
    handleScroll: { vertTouchDrag: false },
  }
  const line = { lineWidth: 1, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false } as const
  // Sized from the start: the zoom set below is wrong on a chart that is still 0 pixels wide
  const sizeOf = (box: HTMLElement) => ({ width: box.clientWidth, height: box.clientHeight })
  priceChart = createChart(priceBox.value, { ...options, ...sizeOf(priceBox.value) })
  rsiChart = createChart(rsiBox.value, {
    ...options,
    ...sizeOf(rsiBox.value),
    timeScale: { visible: false },
  })
  series = {
    candles: priceChart.addCandlestickSeries({ borderVisible: false }),
    pattern: priceChart.addLineSeries({ ...line, lineWidth: 2 }),
    neckline: priceChart.addLineSeries({ ...line, lineStyle: LineStyle.Dashed }),
    fast: priceChart.addLineSeries(line),
    slow: priceChart.addLineSeries(line),
    long: priceChart.addLineSeries(line),
    rsi: rsiChart.addLineSeries({
      ...line,
      lastValueVisible: true,
      autoscaleInfoProvider: () => ({ priceRange: { minValue: 10, maxValue: 90 } }),
    }),
  }
  for (const price of [70, 30]) {
    series.rsi.createPriceLine({ price, color: '#8886', lineWidth: 1, lineStyle: LineStyle.Dashed, axisLabelVisible: false })
  }

  // Scrolling one chart scrolls the other
  const sync = (from: IChartApi, to: IChartApi) =>
    from.timeScale().subscribeVisibleLogicalRangeChange((range) => {
      if (syncing || !range) return
      syncing = true
      to.timeScale().setVisibleLogicalRange(range)
      syncing = false
    })
  sync(priceChart, rsiChart)
  sync(rsiChart, priceChart)

  trades = new TradesPrimitive()
  series.candles.attachPrimitive(trades)

  applyColors()
  showData()
})

onBeforeUnmount(() => {
  removed = true
  priceChart?.remove()
  rsiChart?.remove()
  priceChart = rsiChart = series = trades = undefined
})

watch(() => props.data, showData)
watch(() => props.bar, showBar)
watch(showTrades, redraw)
watch(showIct, redraw)
watch([() => props.structureTouch, () => props.emaTouch], redraw)
watch(showProfile, (enabled) => {
  const scale = priceChart?.timeScale()
  const range = scale?.getVisibleLogicalRange()
  if (range && scale && props.data) {
    const count = props.data.chart.candles.length
    if (range.to >= count - 1) {
      const fraction = (market.value || props.data?.signal?.active ? .22 : .04) + (enabled ? .17 : 0)
      const end = count + (range.to - range.from) * fraction
      scale.setVisibleLogicalRange({ from: end - (range.to - range.from), to: end })
    }
  }
  redraw()
})
watch(showStructure, () => {
  drawPatterns()
  redraw()
})
watch(layers, () => { drawPatterns(); redraw() })
watch(theme, () => nextTick(applyColors))
</script>

<template>
  <figure class="chart" :aria-label="label" :aria-busy="loading">
    <figcaption class="legend">
      <label v-if="data?.chart.marketStructure" class="toggle mode">
        <input v-model="showStructure" type="checkbox" /> {{ tr('Market structure', 'រចនាសម្ព័ន្ធទីផ្សារ') }}
      </label>
      <label v-if="ictRange" class="toggle"><input v-model="showIct" type="checkbox" /> ICT · Premium / Discount</label>
      <label v-if="hasVolume" class="toggle"><input v-model="showProfile" type="checkbox" /> {{ tr('Volume profile', 'បរិមាណជួញដូរតាមតម្លៃ') }}</label>
      <template v-if="!market">
        <span class="key key--fast">{{ text.ema(9) }}</span>
        <span class="key key--slow">{{ text.ema(21) }}</span>
        <span class="key key--long">{{ text.ema(200) }}</span>
        <label class="toggle"><input v-model="showTrades" type="checkbox" /> {{ text.showTrades }}</label>
        <label v-if="data?.chart.patterns" class="toggle"><input v-model="layers.patterns" type="checkbox" /> {{ tr('Patterns', 'ទម្រង់ក្រាហ្វ') }}</label>
        <template v-if="structure">
          <label class="toggle"><input v-model="layers.levels" type="checkbox" /> {{ tr('Levels', 'កម្រិតតម្លៃ') }}</label>
          <label class="toggle"><input v-model="layers.zones" type="checkbox" /> {{ tr('Zones', 'តំបន់') }}</label>
          <label class="toggle"><input v-model="layers.trends" type="checkbox" /> {{ tr('Trendlines', 'បន្ទាត់និន្នាការ') }}</label>
          <label class="toggle"><input v-model="layers.events" type="checkbox" /> {{ tr('Breakouts & reversals', 'ការបំបែក និងការប្ដូរទិស') }}</label>
        </template>
      </template>
      <span v-else-if="!showIct || !ictRange">{{ tr('Swings · Supply & demand · FVG retests', 'កំពូល និងបាត · តំបន់ Supply និង Demand · Retest FVG') }}</span>
      <span v-if="showIct && ictRange">
        {{ tr('50 closed candles', 'ទៀនបិទចុងក្រោយ ៥០') }} · {{ ictRange.zone }} · EQ 50% {{ formatNumber(ictRange.mid) }}
      </span>
    </figcaption>
    <div class="price">
      <div ref="priceBox" class="fill" @pointerdown.capture="onPress" @pointermove.capture="onDrag" @wheel.capture.passive="stop" @dblclick="onRelease" />
      <ChartZoomBar v-if="data" :auto-fit="autoFit" @zoom="zoom" @move="move" @reset="reset" @fit="setAutoFit(true)" />
      <template v-if="!data && loading">
        <ChartSkeleton kind="candles" />
        <p class="visually-hidden" role="status">{{ text.loading }}</p>
      </template>
    </div>
    <p class="rsi-label">
      {{ text.rsi }}
      <span v-if="showProfile && hasVolume">{{ tr('Estimated volume · visible candles · 70% value area', 'បរិមាណប៉ាន់ស្មាន · ទៀនលើអេក្រង់ · Value area 70%') }}</span>
      <template v-if="layers.levels">
        <span v-for="level in structure?.levels" :key="level.kind"
          :class="level.kind === 'Support' ? 'is-up' : 'is-down'">
          {{ level.kind === 'Support' ? text.analysis.support : text.analysis.resistance }} {{ formatNumber(level.price) }}
        </span>
      </template>
      <span v-if="data" class="timezone">{{ text.timezone(data.tz) }}</span>
    </p>
    <div class="rsi">
      <div ref="rsiBox" class="fill" />
      <ChartSkeleton v-if="!data && loading" kind="line" />
    </div>
    <div v-if="market" class="patterns" role="status">
      <p v-if="structureTouch">{{ text.signal.touched[structureTouch] }} · {{ tr('Waiting for the candle to close', 'កំពុងរង់ចាំទៀនបិទ') }}</p>
      <p v-else-if="plan">
        <b :class="plan.side === 'BUY' ? 'is-up' : 'is-down'">FVG {{ plan.side }}</b>
        · {{ plan.time === market.asOf ? tr('Retest confirmed', 'Retest បានបញ្ជាក់ហើយ') : tr('Earlier signal', 'សញ្ញាពីមុន') }}
        · {{ text.signal.entry }} {{ formatNumber(plan.entry) }} · {{ text.signal.stopLoss }} {{ formatNumber(plan.stop) }} · {{ text.signal.takeProfit }} {{ formatNumber(plan.target) }}
      </p>
      <p v-else-if="market.gap">
        <strong>{{ market.gap.up ? tr('Watching bullish gap', 'កំពុងតាមមើល FVG ឡើង') : tr('Watching bearish gap', 'កំពុងតាមមើល FVG ចុះ') }}</strong>
        · {{ formatNumber(market.gap.low) }} – {{ formatNumber(market.gap.high) }} · {{ tr('Waiting for a retest', 'រង់ចាំតម្លៃត្រឡប់មក Retest') }}
      </p>
      <p v-else>{{ tr('Waiting for a swing break and a fair value gap (FVG).', 'រង់ចាំតម្លៃបំបែកកំពូល ឬបាត ហើយបង្កើត FVG។') }}</p>
      <small>{{ tr('Closed candles through', 'គិតត្រឹមទៀនបិទនៅ') }} {{ data?.metrics.last_closed }} · {{ tr('FVG alerts use the bot’s selected timeframe.', 'សារ FVG ប្រើចន្លោះពេលដែលបានជ្រើសរើសក្នុងបូត។') }}</small>
    </div>
    <div v-if="patterns" class="patterns">
      <p v-if="outline"><strong>{{ outline.name }}</strong> · {{ outline.status }}</p>
      <p v-if="patterns.formation"><strong>{{ patterns.formation.name }}</strong> · {{ patterns.formation.detail }}</p>
      <p v-if="patterns.shape"><strong>{{ patterns.shape.name }}</strong> · {{ patterns.shape.detail }}</p>
      <p v-if="!outline && !patterns.formation && !patterns.shape">{{ tr('No recent formation or last-candle pattern detected.', 'មិនទាន់ឃើញទម្រង់ក្រាហ្វថ្មីៗទេ។') }}</p>
      <small>{{ tr('Closed candles only · Patterns do not trigger trades.', 'គិតតែទៀនដែលបិទរួច · ទម្រង់ក្រាហ្វមិនមែនជាសញ្ញាចូលទេ។') }}</small>
    </div>
  </figure>
</template>

<style scoped>
.chart {
  display: flex;
  flex-direction: column;
  min-width: 0;
  overflow: hidden;
  background: var(--surface);
}

.legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px 16px;
  padding: 12px 16px;
  color: var(--muted);
  font-size: 0.8rem;
}

.key::before {
  content: '';
  display: inline-block;
  width: 14px;
  height: 2px;
  margin-right: 6px;
  vertical-align: middle;
  background: var(--key);
}

.key--fast { --key: var(--warm); }
.key--slow { --key: var(--accent); }
.key--long { --key: var(--fg); }

.toggle {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-left: auto;
}

.toggle.mode { margin-left: 0; }
.toggle + .toggle { margin-left: 0; }

.patterns {
  padding: 8px 16px;
  border-top: 1px solid var(--line);
  font-size: 0.82rem;
  line-height: 1.5;
}

.patterns strong { color: var(--accent); }
.patterns small { color: var(--muted); }

.toggle input {
  accent-color: var(--accent);
}

.price {
  position: relative;
  flex: 1;
  min-height: 0;
}

@media (hover: hover) {
  .price:not(:hover, :focus-within) :deep(.zoom) { opacity: 0; }
}

.fill {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.rsi-label {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 8px 16px 4px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 0.8rem;
}

.timezone {
  margin-left: auto;
}

.rsi {
  position: relative;
  flex-shrink: 0;
  height: 20%;
  min-height: 100px;
}

/* Narrow screens scroll, so the chart needs its own height */
@media (max-width: 1023px) {
  .price {
    flex: none;
    height: clamp(300px, 50dvh, 520px);
  }

  .rsi {
    height: 110px;
  }
}
</style>
