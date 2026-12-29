// Small helpers to talk to the Laravel API (backend-laravel/).
import { about } from '~/data/about'
import type { TimelineEntry, TimelineKind, Timelines } from '~/utils/timeline'

interface LaravelError {
  statusCode?: number
  data?: { message?: string; errors?: Record<string, string[]> }
}

/** Laravel sends { message, errors: { field: [text, ...] } }. This keeps the first text of each field. */
export function apiError(err: unknown) {
  const { statusCode, data } = err as LaravelError
  const errors = Object.fromEntries(Object.entries(data?.errors ?? {}).map(([field, texts]) => [field, texts[0] ?? '']))
  return { status: statusCode, message: data?.message, errors: Object.keys(errors).length ? errors : undefined }
}

/** Dashboard requests. Sends Laravel's CSRF token back, for browsers that don't say where a request comes from. */
export function adminFetch<T>(path: string, options: { method?: 'GET' | 'POST' | 'PUT' | 'DELETE'; body?: Record<string, unknown> | FormData } = {}) {
  const token = document.cookie.match(/(?:^|; )XSRF-TOKEN=([^;]*)/)?.[1]
  return $fetch<T>(`/api/admin/${path}`, {
    ...options,
    headers: { Accept: 'application/json', ...(token && { 'X-XSRF-TOKEN': decodeURIComponent(token) }) },
  })
}

/** Experience and education. A list never saved in the dashboard shows the text in app/data/about.ts. */
export async function fetchTimelines(admin = false): Promise<Timelines> {
  type Response = Record<TimelineKind, TimelineEntry[] | null>
  const saved = admin ? await adminFetch<Response>('timeline') : await $fetch<Response>('/api/timeline')
  return { experience: saved.experience ?? about.experience, education: saved.education ?? about.education }
}
