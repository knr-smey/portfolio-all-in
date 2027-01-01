import type { IChartApi } from 'lightweight-charts'

interface Range { from: number; to: number }

const MIN_CANDLES = 8
const DRAG_START = 5 // pixels before the chart library starts a drag

/**
 * Zoom and move like TradingView. The chart library already zooms with the wheel, a pinch and the
 * two axes; this adds the buttons, and dragging the chart up and down with the mouse.
 */
export function useChartZoom(getChart: () => IChartApi | undefined, getCount: () => number, getHome: () => Range) {
  const autoFit = ref(true) // the price axis fits the candles on screen by itself
  let frame = 0
  let goal: Range | undefined // where a running animation ends, so fast clicks add up
  let press: { x: number; y: number } | undefined

  const axis = () => getChart()?.priceScale('right')

  function setAutoFit(on: boolean) {
    axis()?.applyOptions({ autoScale: on })
    autoFit.value = on
  }

  function stop() {
    cancelAnimationFrame(frame)
    goal = undefined
  }

  function glide(to: Range) {
    const from = getChart()?.timeScale().getVisibleLogicalRange()
    if (!from) return
    stop()
    const set = (range: Range) => getChart()?.timeScale().setVisibleLogicalRange(range)
    if (prefersReducedMotion()) return set(to)
    goal = to
    const start = performance.now()
    const step = (now: number) => {
      const t = Math.min(1, Math.max(0, (now - start) / 180))
      const eased = 1 - (1 - t) ** 3
      set({ from: from.from + (to.from - from.from) * eased, to: from.to + (to.to - from.to) * eased })
      if (t < 1) frame = requestAnimationFrame(step)
      else goal = undefined
    }
    frame = requestAnimationFrame(step)
  }

  const current = () => goal ?? getChart()?.timeScale().getVisibleLogicalRange()

  /** Below 1 zooms in, above 1 zooms out. The newest candle stays in place while it is on screen. */
  function zoom(factor: number) {
    const range = current()
    if (!range) return
    const last = getCount() - 1
    const size = range.to - range.from
    const next = Math.min(Math.max(size * factor, MIN_CANDLES), Math.max(getCount() * 1.3, MIN_CANDLES))
    const anchor = last >= range.from && last <= range.to ? last : (range.from + range.to) / 2
    const from = anchor - ((anchor - range.from) / size) * next
    glide({ from, to: from + next })
  }

  /** Moves by a part of the screen: -0.3 is back in time. */
  function move(part: number) {
    const range = current()
    if (!range) return
    const by = (range.to - range.from) * part
    glide({ from: range.from + by, to: range.to + by })
  }

  function reset() {
    setAutoFit(true)
    glide(getHome())
  }

  // The library only drags the price up and down when auto-fit is already off as the drag starts.
  // A sideways drag keeps auto-fit on.
  function onPress(e: PointerEvent) {
    stop()
    press = undefined
    const chart = getChart()
    if (!chart || e.pointerType !== 'mouse' || e.button !== 0) return
    const box = (e.currentTarget as HTMLElement).getBoundingClientRect()
    const onPrices = e.clientX > box.right - chart.priceScale('right').width()
    const onTimes = e.clientY > box.bottom - chart.timeScale().height()
    if (!onPrices && !onTimes) press = { x: e.clientX, y: e.clientY }
  }

  function onDrag(e: PointerEvent) {
    if (!press) return
    const x = Math.abs(e.clientX - press.x)
    const y = Math.abs(e.clientY - press.y)
    if (x + y < DRAG_START) return
    press = undefined
    if (y > x / 2) setAutoFit(false)
  }

  /** Dragging or double-clicking the price axis also changes auto-fit, inside the library. */
  function onRelease() {
    press = undefined
    requestAnimationFrame(() => { autoFit.value = axis()?.options().autoScale ?? true })
  }

  onMounted(() => window.addEventListener('pointerup', onRelease))
  onBeforeUnmount(() => {
    stop()
    window.removeEventListener('pointerup', onRelease)
  })

  return { autoFit, setAutoFit, zoom, move, reset, stop, onPress, onDrag, onRelease }
}
