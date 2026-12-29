// Experience and education entries: shape and checks for the dashboard.
// Laravel checks again with the same limits (backend-laravel/app/Http/Requests/TimelineRequest.php).

export interface TimelineEntry {
  /** e.g. "2024 — Now" */
  slug?: string
  isPublic?: boolean
  period: string
  title: string
  place: string
  description?: string
  highlights?: string[]
}

export const TIMELINE_KINDS = ['experience', 'education'] as const
export type TimelineKind = (typeof TIMELINE_KINDS)[number]
export type Timelines = Record<TimelineKind, TimelineEntry[]>

const REQUIRED = { period: 'Please add the years.', title: 'Please add a title.', place: 'Please add the place.' } as const
const MAX = { entries: 50, line: 200, text: 2000, highlights: 20 }

/** Errors by "<entry number>.<field>", e.g. { "0.title": "Please add a title." } */
export type TimelineErrors = Record<string, string>

const clean = (value: unknown) => (typeof value === 'string' ? value.trim() : '')

/** Laravel names fields "entries.0.title"; the form uses "0.title". */
export const fieldErrors = (errors: TimelineErrors): TimelineErrors =>
  Object.fromEntries(
    Object.entries(errors).map(([field, text]) => [
      field === 'entries' ? 'list' : field.replace(/^entries\./, '').replace(/\.highlights\.\d+$/, '.highlights'),
      text,
    ]),
  )

/** Trims every field and drops anything unknown. `entries` is safe to save only when `errors` is empty. */
export function validateTimeline(input: unknown): { entries: TimelineEntry[]; errors: TimelineErrors } {
  const errors: TimelineErrors = {}
  if (!Array.isArray(input) || input.length > MAX.entries) {
    return { entries: [], errors: { list: `Please send a list of up to ${MAX.entries} entries.` } }
  }

  const entries = input.map((raw, i) => {
    const item = (raw ?? {}) as Record<string, unknown>
    const entry: TimelineEntry = { period: clean(item.period), title: clean(item.title), place: clean(item.place) }

    if (typeof item.slug === 'string') entry.slug = item.slug
    entry.isPublic = item.isPublic !== false

    for (const field of ['period', 'title', 'place'] as const) {
      if (!entry[field]) errors[`${i}.${field}`] = REQUIRED[field]
      else if (entry[field].length > MAX.line) errors[`${i}.${field}`] = `Please keep it under ${MAX.line} characters.`
    }

    const description = clean(item.description)
    if (description.length > MAX.text) errors[`${i}.description`] = `Please keep it under ${MAX.text} characters.`
    if (description) entry.description = description

    const highlights = (Array.isArray(item.highlights) ? item.highlights : []).map(clean).filter(Boolean)
    if (highlights.length > MAX.highlights || highlights.some((h) => h.length > MAX.line)) {
      errors[`${i}.highlights`] = `Please use up to ${MAX.highlights} lines, each under ${MAX.line} characters.`
    }
    if (highlights.length) entry.highlights = highlights
    return entry
  })

  return { entries, errors }
}
