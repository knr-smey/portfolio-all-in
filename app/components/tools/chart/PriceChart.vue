<script setup lang="ts">
// Candles with moving averages, RSI below, and the strategy's trades drawn on top.
import type { IChartApi, ISeriesApi, LineData, Time, WhitespaceData } from 'lightweight-charts'
import type { Candle, ChartData, LinePoint } from '~/types/chart'
import { chartText as text } from '~/data/tools/chart'

const props = defineProps<{ data: ChartData | null; bar: Candle | null; loading: boolean; label: string }>()

const { theme } = useTheme()
const priceBox = ref<HTMLElement>()
const rsiBox = ref<HTMLElement>()
const overlay = ref<HTMLCanvasElement>()
const showTrades = ref(true)

type Line = ISeriesApi<'Line'>
let priceChart: IChartApi | undefined
let rsiChart: IChartApi | undefined
let series: { candles: ISeriesApi<'Candlestick'>; fast: Line; slow: Line; long: Line; rsi: Line } | undefined
let colors: ChartColors
let candles = new Map<number, Candle>()
let shownKey = '' // market + candle size on screen: a new one resets the zoom
let frame = 0
let resizer: ResizeObserver | undefined
let removed = false
let syncing = false // true while one chart is moving the other

// Our times are plain numbers; the chart library wants its own branded type
const points = (line: LinePoint[]) => line as unknown as (LineData<Time> | WhitespaceData<Time>)[]

function redraw() {
  cancelAnimationFrame(frame)
  frame = requestAnimationFrame(() => {
    if (!overlay.value || !priceChart || !series) return
    drawTrades(overlay.value, priceChart, series.candles, showTrades.value ? props.data : null, candles, colors)
  })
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
  series.rsi.setData(points(chart?.rsi ?? []))
  syncing = false
  candles = new Map(chart?.candles.map((c) => [c.time, c]))

  const key = props.data ? `${props.data.symbol} ${props.data.candle_seconds}` : ''
  if (chart && key !== shownKey) {
    const count = chart.candles.length
    const visible = window.innerWidth < 720 ? 60 : 140
    const range = { from: count - visible, to: count + 6 }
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
  redraw()
}

onMounted(async () => {
  const { createChart, CrosshairMode, LineStyle } = await import('lightweight-charts')
  if (removed || !priceBox.value || !rsiBox.value) return

  const options = {
    autoSize: true,
    layout: { fontFamily: 'Manrope, system-ui, sans-serif', fontSize: 11 },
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
  // The TradingView credit (required by the library's licence) is on the price chart
  rsiChart = createChart(rsiBox.value, {
    ...options,
    ...sizeOf(rsiBox.value),
    layout: { ...options.layout, attributionLogo: false },
    timeScale: { visible: false },
  })
  series = {
    candles: priceChart.addCandlestickSeries({ borderVisible: false }),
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

  priceChart.timeScale().subscribeVisibleLogicalRangeChange(redraw)
  priceChart.subscribeCrosshairMove(redraw) // also runs while the price scale is dragged
  resizer = new ResizeObserver(redraw)
  resizer.observe(priceBox.value)

  applyColors()
  showData()
})

onBeforeUnmount(() => {
  removed = true
  cancelAnimationFrame(frame)
  resizer?.disconnect()
  priceChart?.remove()
  rsiChart?.remove()
  priceChart = rsiChart = series = undefined
})

watch(() => props.data, showData)
watch(() => props.bar, showBar)
watch(showTrades, redraw)
watch(theme, () => nextTick(applyColors))
</script>

<template>
  <figure class="chart" :aria-label="label" :aria-busy="loading">
    <figcaption class="legend">
      <span class="key key--fast">{{ text.ema(9) }}</span>
      <span class="key key--slow">{{ text.ema(21) }}</span>
      <span class="key key--long">{{ text.ema(200) }}</span>
      <label class="toggle"><input v-model="showTrades" type="checkbox" /> {{ text.showTrades }}</label>
    </figcaption>
    <div class="price">
      <div ref="priceBox" class="fill" />
      <canvas ref="overlay" class="fill overlay" aria-hidden="true" />
      <p v-if="!data && loading" class="loading" role="status">{{ text.loading }}</p>
    </div>
    <p class="rsi-label">
      {{ text.rsi }}
      <span v-if="data" class="timezone">{{ text.timezone(data.tz) }}</span>
    </p>
    <div ref="rsiBox" class="rsi" />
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

.toggle input {
  accent-color: var(--accent);
}

.price {
  position: relative;
  flex: 1;
  min-height: 0;
}

.fill {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.overlay {
  z-index: 3;
  pointer-events: none;
}

.loading {
  position: absolute;
  inset: 0;
  z-index: 4;
  display: grid;
  place-items: center;
  color: var(--muted);
}

.rsi-label {
  display: flex;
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
