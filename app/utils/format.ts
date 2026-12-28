/** Seconds → "3:15" or "1:02:05". */
export function formatDuration(seconds: number): string {
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = String(seconds % 60).padStart(2, '0')
  return h ? `${h}:${String(m).padStart(2, '0')}:${s}` : `${m}:${s}`
}

/** Bytes → "820 KB", "20.6 MB" or "268 MB". */
export function formatBytes(bytes: number): string {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`
  return `${(bytes / 1024 / 1024).toFixed(bytes < 100 * 1024 * 1024 ? 1 : 0)} MB`
}

/** "2026-12-27" → "27 Dec 2026". */
export function formatDate(date: string): string {
  return new Date(date).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
}

/** 4210.5 → "4,210.50". Missing values become a dash. */
export function formatNumber(value: number | null | undefined, digits = 2): string {
  if (value == null) return '—'
  return value.toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits })
}

/** 1.5 → "+1.50", -1.5 → "−1.50". */
export function formatSigned(value: number | null | undefined, digits = 2): string {
  if (value == null) return '—'
  return `${value > 0 ? '+' : value < 0 ? '−' : ''}${formatNumber(Math.abs(value), digits)}`
}

/** CSS class for a gain or a loss (styled in ChartTool.vue). */
export function gainClass(value: number | null | undefined): string {
  return !value ? '' : value > 0 ? 'is-up' : 'is-down'
}
