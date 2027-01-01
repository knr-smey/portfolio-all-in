import type { SeriesAttachedParameter, Time } from 'lightweight-charts'
import type { Candle, MarketStructure } from '~/types/chart'
import type { ChartColors } from './chartOverlay'
import { volumeProfile } from './volumeProfile'

export function drawMarket(
  ctx: CanvasRenderingContext2D, width: number, height: number,
  { chart, series }: SeriesAttachedParameter<Time, 'Candlestick'>,
  colors: ChartColors, market?: MarketStructure | null, profile?: Candle[],
) {
  const scale = chart.timeScale()
  const x = (t: number) => scale.timeToCoordinate(t as Time)
  const y = (price: number) => series.priceToCoordinate(price)
  ctx.save()
  ctx.font = '600 11px Manrope, system-ui, sans-serif'
  ctx.textBaseline = 'middle'
  const occupied: number[][] = []
  function label(text: string, at: number, top: number, color: string) {
    const w = ctx.measureText(text).width + 8
    const left = Math.max(0, Math.min(width - w, at - w / 2))
    if (top < 8 || top > height - 8) return
    if (occupied.some(([l = 0, r = 0, t = 0]) => left < r && left + w > l && Math.abs(t - top) < 17)) return
    occupied.push([left, left + w, top])
    ctx.fillStyle = colors.bg
    ctx.fillRect(left, top - 8, w, 16)
    ctx.fillStyle = color
    ctx.fillText(text, left + 4, top)
  }
  function block(left: number, right: number, a: number, b: number, color: string, opacity: number) {
    ctx.globalAlpha = opacity
    ctx.fillStyle = color
    ctx.fillRect(left, a, right - left, b - a)
    ctx.globalAlpha = 1
  }
  const range = scale.getVisibleLogicalRange()
  const histogram = profile && range && volumeProfile(profile.slice(Math.max(0, Math.ceil(range.from)), Math.floor(range.to) + 1))
  const edge = histogram ? width * .83 : width
  if (histogram) {
    const { bins, low, step, peak, poc, left, right } = histogram
    bins.forEach((value, i) => {
      const top = y(low + (i + 1) * step), bottom = y(low + i * step)
      if (top == null || bottom == null) return
      const color = i === poc ? colors.warm : i >= left && i <= right ? colors.accent : colors.muted
      block(width - width * .16 * value / peak, width, top, Math.max(top + 1, bottom - 1), color, i === poc ? .82 : .36)
    })
    for (const [name, bin] of [['POC', poc + .5], ['VAH', right + 1], ['VAL', left]] as const) {
      const pos = y(low + bin * step)
      if (pos != null) label(name, width - 19, pos, colors.fg)
    }
  }
  if (market) {
    const { plan, gap } = market
    if (plan) {
      const start = x(plan.time), entry = y(plan.entry), stop = y(plan.stop), target = y(plan.target)
      if (start != null && entry != null && stop != null && target != null && start < width) {
        const end = Math.min(width, Math.max(edge, start + 40))
        block(start, end, entry, target, colors.up, .16)
        block(start, end, entry, stop, colors.down, .22)
        for (const [name, pos, color] of [['Entry', entry, colors.fg], ['Stop', stop, colors.down], ['Target', target, colors.up]] as const) {
          block(start, end, pos, pos + 1, color, .9)
          label(name, end - 26, pos, color)
        }
      }
    }
    for (const zone of [...market.zones, ...(gap ? [gap] : [])]) {
      const start = x(zone.time), top = y(zone.high), bottom = y(zone.low)
      if (start == null || top == null || bottom == null || start >= width) continue
      const end = Math.max(start, edge)
      const color = zone === gap ? colors.warm : zone.up ? colors.up : colors.down
      block(start, end, top, bottom, color, zone === gap ? .22 : .11)
      if (end - start > 42) label(zone === gap ? 'FVG' : zone.up ? 'Demand' : 'Supply',
        Math.max(0, start) + 32, (top + bottom) / 2, color)
    }
    for (const event of [...market.events].reverse()) {
      const a = x(event.start), b = x(event.end), pos = y(event.price)
      if (a == null || b == null || pos == null || b < 0 || a > width) continue
      const color = event.up ? colors.up : colors.down
      block(a, b, pos, pos + 1.5, color, .95)
      label(event.name, (Math.max(0, a) + Math.min(width, b)) / 2, pos + (event.up ? -11 : 11), color)
    }
  }
  ctx.restore()
}
