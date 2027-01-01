import type { Candle } from '~/types/chart'

// Approximate traded volume by allocating each bar uniformly across its high-low range.
export function volumeProfile(candles: Candle[], count = 36) {
  const bars = candles.filter(c => c.volume != null && c.volume > 0)
  if (!bars.length) return null
  const low = Math.min(...bars.map(c => c.low))
  const high = Math.max(...bars.map(c => c.high))
  const step = (high - low) / count
  if (!(step > 0)) return null
  const bins = Array<number>(count).fill(0)
  const index = (price: number) => Math.min(count - 1, Math.floor((price - low) / step))
  for (const c of bars) {
    const range = c.high - c.low
    for (let i = index(c.low); i <= index(c.high); i++) {
      const overlap = Math.min(c.high, low + (i + 1) * step) - Math.max(c.low, low + i * step)
      bins[i] = bins[i]! + c.volume! * (range ? Math.max(0, overlap) / range : 1)
    }
  }
  const peak = Math.max(...bins)
  const poc = bins.indexOf(peak)
  const threshold = bins.reduce((sum, v) => sum + v, 0) * .7
  let left = poc, right = poc, filled = peak
  while (filled < threshold && (left > 0 || right < count - 1)) {
    if ((bins[left - 1] ?? -1) > (bins[right + 1] ?? -1)) filled += bins[--left]!
    else filled += bins[++right]!
  }
  return { low, step, bins, peak, poc, left, right }
}
