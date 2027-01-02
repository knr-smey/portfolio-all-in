// Draws the strategy's trades on the price chart: entry and exit
// tags for finished trades, and profit / loss zones for the open one.
import type { ISeriesPrimitive, ISeriesPrimitivePaneView, SeriesAttachedParameter, Time } from 'lightweight-charts'
import { chartTargets } from './chartTargets'
import { drawMarket } from './marketDrawing'
import type { Candle, ChartData, ChartStructure, MarketStructure, StructureSignal, Position } from '~/types/chart'

export interface ChartColors {
  bg: string
  fg: string
  muted: string
  line: string
  up: string
  down: string
  warm: string
  accent: string
}

/** The site's colours for the current theme (a canvas can't use CSS variables itself). */
export function readChartColors(): ChartColors {
  const style = getComputedStyle(document.documentElement)
  const get = (name: string) => style.getPropertyValue(name).trim()
  return {
    bg: get('--surface'),
    fg: get('--fg'),
    muted: get('--muted'),
    line: get('--line'),
    up: get('--success'),
    down: get('--danger'),
    warm: get('--warm'),
    accent: get('--accent'),
  }
}

/** "#d97757" + 0.2 → "rgba(217, 119, 87, 0.2)" */
export function withAlpha(hex: string, alpha: number): string {
  const n = parseInt(hex.slice(1), 16)
  return `rgba(${n >> 16}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`
}

interface Box { x: number; y: number; w: number; h: number }

/** What to draw. Changed by PriceChart, which then calls `update()`. */
export interface TradesView {
  projection?: StructureSignal | null
  ict?: { time: number; high: number; low: number; mid: number }
  market?: MarketStructure | null
  profile?: Candle[]
  structure?: ChartStructure | null
  layers: { levels: boolean; zones: boolean; trends: boolean; patterns: boolean }
  data: ChartData | null
  candles: Map<number, Candle>
  colors: ChartColors
}

/** Part of the chart itself (a "primitive"), so the tags move in the same frame as the candles. */
export class TradesPrimitive implements ISeriesPrimitive<Time> {
  private attachedTo?: SeriesAttachedParameter<Time, 'Candlestick'>
  private readonly views: ISeriesPrimitivePaneView[] = [{
    zOrder: () => 'bottom',
    renderer: () => ({
      draw: (target) => target.useMediaCoordinateSpace(({ context, mediaSize }) => {
        if (this.attachedTo && this.view?.projection) {
          drawProjection(context, mediaSize.width, mediaSize.height, this.attachedTo, this.view, false)
        }
        if (this.attachedTo && this.view && (this.view.market || this.view.profile || this.view.ict)) {
          drawMarket(context, mediaSize.width, mediaSize.height, this.attachedTo, this.view.colors, this.view.market, this.view.profile, this.view.ict)
        }
        if (this.attachedTo && this.view?.structure) drawStructure(context, mediaSize.width, this.attachedTo, this.view)
      }),
    }),
  }, {
    zOrder: () => 'top',
    renderer: () => ({
      draw: (target) => target.useMediaCoordinateSpace(({ context, mediaSize }) => {
        if (this.attachedTo && this.view?.data) drawTrades(context, mediaSize.width, this.attachedTo, this.view)
        if (this.attachedTo && this.view?.projection) {
          drawProjection(context, mediaSize.width, mediaSize.height, this.attachedTo, this.view, true)
        }
      }),
    }),
  }]

  view?: TradesView

  attached(param: SeriesAttachedParameter<Time>) {
    this.attachedTo = param as SeriesAttachedParameter<Time, 'Candlestick'>
  }

  detached() {
    this.attachedTo = undefined
  }

  // Keep the complete active plan on the scale while its time range is visible.
  autoscaleInfo(_from: number, to: number) {
    const p = this.view?.projection
    if (!p) return null
    const last = this.attachedTo?.series.dataByIndex(Math.floor(to), -1)
    if (!last || Number(last.time) < p.time) return null
    return { priceRange: { minValue: Math.min(p.stop, p.target), maxValue: Math.max(p.stop, p.target) } }
  }

  paneViews() {
    return this.views
  }

  update(view: TradesView) {
    this.view = view
    this.attachedTo?.requestUpdate()
  }
}

// Trades this far outside the screen still count when tags are placed, so tags don't pop in and out at the edges
const MARGIN = 200

function drawTrades(
  ctx: CanvasRenderingContext2D,
  plotW: number,
  { chart, series }: SeriesAttachedParameter<Time, 'Candlestick'>,
  { data, candles, colors }: TradesView,
) {
  const scale = chart.timeScale()
  const range = scale.getVisibleLogicalRange()
  if (!data || !range) return
  const x = (time: number) => scale.timeToCoordinate(time as Time)
  const y = (price: number) => series.priceToCoordinate(price)

  ctx.font = '600 10px Manrope, system-ui, sans-serif'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'

  // A tag that would cover another one is skipped, so the chart never gets crowded
  const placed: Box[] = []
  function tag(cx: number, cy: number, label: string, color: string, below: boolean) {
    const w = ctx.measureText(label).width + 10
    const box = { x: cx - w / 2, y: below ? cy + 5 : cy - 21, w, h: 16 }
    if (placed.some((p) => box.x < p.x + p.w + 3 && box.x + w + 3 > p.x && box.y < p.y + 19 && box.y + 19 > p.y)) return
    placed.push(box)
    ctx.fillStyle = color
    ctx.beginPath()
    ctx.roundRect(box.x, box.y, w, box.h, 4)
    ctx.fill()
    ctx.fillStyle = colors.bg
    ctx.fillText(label, box.x + w / 2, box.y + 8.5)
  }

  function tagEntry(p: Position, at: number) {
    const candle = candles.get(p.t1)
    const buy = p.side === 'BUY'
    const edge = candle && y(buy ? candle.low : candle.high)
    if (edge != null) tag(at, edge, `${p.side} ${formatNumber(p.entry)}`, buy ? colors.up : colors.down, buy)
  }

  const open = data.chart.positions.find((p) => p.t2 == null)
  if (open) {
    const x1 = x(open.t1)
    if (x1 != null && x1 < plotW) tagEntry(open, x1)
  }

  // Finished trades, newest first; hidden when zoomed far out
  if (plotW / Math.max(1, range.to - range.from) < 3) return
  for (const p of data.chart.positions.filter((p) => p.t2 != null).reverse()) {
    const x1 = x(p.t1)
    const x2 = x(p.t2!)
    if (x1 == null || x2 == null || x2 < -MARGIN || x1 > plotW + MARGIN) continue
    const last = candles.get(p.t2!)
    const buy = p.side === 'BUY'
    const edge = last && y(buy ? last.high : last.low)
    const color = { TP: colors.up, SL: colors.muted, EXIT: colors.warm, OPEN: colors.muted }[p.reason]
    if (edge != null) tag(x2, edge, `${p.reason} ${formatSigned(p.r, 1)}R`, color, !buy)
    tagEntry(p, x1)
  }
}

// Anchor drawings in chart coordinates so panning, zoom and resizes use the same scale as candles.
function drawStructure(
  ctx: CanvasRenderingContext2D,
  width: number,
  { chart, series }: SeriesAttachedParameter<Time, 'Candlestick'>,
  { structure, layers, colors }: TradesView,
) {
  if (!structure) return
  const scale = chart.timeScale()
  const x = (t: number) => scale.timeToCoordinate(t as Time)
  const y = (price: number) => series.priceToCoordinate(price)
  ctx.save()
  function segment(x1: number, y1: number, x2: number, y2: number, color: string, dashed = false) {
    ctx.strokeStyle = color
    ctx.lineWidth = dashed ? 1 : 1.8
    ctx.setLineDash(dashed ? [5, 4] : [])
    ctx.beginPath()
    ctx.moveTo(x1, y1)
    ctx.lineTo(x2, y2)
    ctx.stroke()
  }
  for (const level of structure.levels) {
    const start = x(level.time)
    const mid = y(level.price)
    const edge = y(level.price + level.radius)
    if (start == null || mid == null || edge == null || start > width) continue
    const support = level.kind === 'Support'
    const color = support ? colors.up : colors.down
    const left = Math.max(0, start)
    if (layers.zones) {
      const radius = Math.max(2, Math.abs(mid - edge))
      ctx.fillStyle = withAlpha(color, .12)
      ctx.fillRect(left, mid - radius, width - left, 2 * radius)
    }
    if (layers.levels) {
      segment(left, mid, width, mid, color, true)
    }
  }
  function line(points: { time: number; value?: number }[], color: string) {
    const [a, b] = points
    if (a?.value == null || b?.value == null) return
    const x1 = x(a.time), x2 = x(b.time), y1 = y(a.value), y2 = y(b.value)
    if (x1 != null && x2 != null && y1 != null && y2 != null) segment(x1, y1, x2, y2, color)
  }
  if (layers.trends) {
    for (const trend of structure.trends) line(trend.points, trend.rising ? colors.up : colors.down)
  }
  if (layers.patterns && structure.outline) {
    for (const path of structure.outline.lines) line(path, colors.warm)
  }
  ctx.restore()
}

// Shade behind the candles, then draw compact labels above them. The connecting
// lines preserve the exact price even when two labels need extra vertical space.
function drawProjection(
  ctx: CanvasRenderingContext2D, width: number, height: number,
  { chart, series }: SeriesAttachedParameter<Time, 'Candlestick'>,
  { projection: plan, colors, profile }: TradesView, labels: boolean,
) {
  if (!plan || height < 100) return
  const x = chart.timeScale().timeToCoordinate(plan.time as Time)
  if (x == null || x >= width) return
  const start = Math.max(0, x)
  const end = Math.min(width, Math.max(start + 52, width * (profile ? .83 : 1)))
  const levels = [
    { name: 'SL', price: plan.stop, color: colors.down },
    { name: 'Entry', price: plan.entry, color: colors.fg },
    ...chartTargets(plan.entry, plan.target).map(t => ({ ...t, color: colors.up })),
    { name: 'Final TP', price: plan.target, color: colors.up },
  ].map(t => ({ ...t, y: Number(series.priceToCoordinate(t.price)) }))
  ctx.save()
  if (!labels) {
    const entry = levels[1]!.y
    for (const level of [levels[0]!, levels.at(-1)!]) {
      ctx.fillStyle = withAlpha(level.color, .16)
      ctx.fillRect(start, entry, end - start, level.y - entry)
    }
    for (const level of levels) {
      ctx.fillStyle = withAlpha(level.color, .14)
      ctx.fillRect(start, level.y - 4, end - start, 8)
      ctx.fillStyle = withAlpha(level.color, .85)
      ctx.fillRect(start, level.y, end - start, 1)
    }
  } else {
    ctx.font = '600 11px Manrope, system-ui, sans-serif'
    ctx.textBaseline = 'middle'
    const visible = levels.filter(t => t.y >= 0 && t.y <= height).sort((a, b) => a.y - b.y)
    let previous = -10
    visible.forEach((level, i) => {
      const bottom = height - 10 - (visible.length - i - 1) * 20
      const center = Math.min(bottom, Math.max(previous + 20, level.y))
      previous = center
      const full = level.name + '  ' + formatNumber(level.price)
      const label = ctx.measureText(full).width + 20 < end - start ? full : level.name
      const w = ctx.measureText(label).width + 12
      const left = end - w - 3
      ctx.strokeStyle = level.color
      ctx.beginPath()
      ctx.moveTo(left - 12, level.y)
      ctx.lineTo(left, center)
      ctx.stroke()
      ctx.fillStyle = colors.bg
      ctx.beginPath()
      ctx.roundRect(left, center - 8, w, 16, 3)
      ctx.fill()
      ctx.fillStyle = level.color
      ctx.fillText(label, left + 6, center)
    })
  }
  ctx.restore()
}
