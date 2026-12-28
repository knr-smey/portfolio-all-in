// Draws the strategy's trades on a transparent canvas on top of the price chart: entry and exit
// tags for finished trades, and profit / loss zones for the open one.
import type { IChartApi, ISeriesApi, Time } from 'lightweight-charts'
import type { Candle, ChartData, Position } from '~/types/chart'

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

export function drawTrades(
  canvas: HTMLCanvasElement,
  chart: IChartApi,
  series: ISeriesApi<'Candlestick'>,
  data: ChartData | null,
  candles: Map<number, Candle>,
  colors: ChartColors,
) {
  const ctx = canvas.getContext('2d')
  if (!ctx) return
  const width = canvas.clientWidth
  const height = canvas.clientHeight
  const dpr = window.devicePixelRatio || 1
  canvas.width = Math.round(width * dpr)
  canvas.height = Math.round(height * dpr)
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  if (!data) return

  const scale = chart.timeScale()
  const plotW = width - chart.priceScale('right').width()
  const range = scale.getVisibleLogicalRange()
  if (!range) return
  const x = (time: number) => scale.timeToCoordinate(time as Time)
  const y = (price: number) => series.priceToCoordinate(price)

  ctx.beginPath()
  ctx.rect(0, 0, plotW, height - scale.height())
  ctx.clip()
  ctx.font = '600 10px Manrope, system-ui, sans-serif'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'

  // A tag that would cover another one is skipped, so the chart never gets crowded
  const placed: Box[] = []
  function tag(cx: number, cy: number, label: string, color: string, below: boolean) {
    const w = ctx!.measureText(label).width + 10
    const box = { x: Math.min(Math.max(cx - w / 2, 4), plotW - w - 4), y: below ? cy + 5 : cy - 21, w, h: 16 }
    if (placed.some((p) => box.x < p.x + p.w + 3 && box.x + w + 3 > p.x && box.y < p.y + 19 && box.y + 19 > p.y)) return
    placed.push(box)
    ctx!.fillStyle = color
    ctx!.beginPath()
    ctx!.roundRect(box.x, box.y, w, box.h, 4)
    ctx!.fill()
    ctx!.fillStyle = colors.bg
    ctx!.fillText(label, box.x + w / 2, box.y + 8.5)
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
    const [entry, tp, sl] = [y(open.entry), y(open.tp), y(open.sl)]
    if (x1 != null && x1 < plotW && entry != null && tp != null && sl != null) {
      const zones: [number, string][] = [[tp, colors.up], [sl, colors.down]]
      for (const [level, color] of zones) {
        ctx.fillStyle = withAlpha(color, 0.1)
        ctx.fillRect(x1, Math.min(entry, level), plotW - x1, Math.abs(level - entry))
      }
      tagEntry(open, x1)
    }
  }

  // Finished trades, newest first; hidden when zoomed far out
  if (plotW / Math.max(1, range.to - range.from) < 3) return
  for (const p of data.chart.positions.filter((p) => p.t2 != null).reverse()) {
    const x1 = x(p.t1)
    const x2 = x(p.t2!)
    if (x1 == null || x2 == null || x2 < 0 || x1 > plotW) continue
    const last = candles.get(p.t2!)
    const buy = p.side === 'BUY'
    const edge = last && y(buy ? last.high : last.low)
    const color = { TP: colors.up, SL: colors.muted, EXIT: colors.warm, OPEN: colors.muted }[p.reason]
    if (edge != null) tag(x2, edge, `${p.reason} ${formatSigned(p.r, 1)}R`, color, !buy)
    tagEntry(p, x1)
  }
}
