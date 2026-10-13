/**
 * Replaces the query string in the address bar without a navigation,
 * so tool settings can be shared by copying the URL.
 */
export function replaceQuery(params: Record<string, string>) {
  const url = new URL(window.location.href)
  url.search = new URLSearchParams(params).toString()
  window.history.replaceState(window.history.state, '', url)
}

/** Reads a single string value from a route query entry. */
export function queryString(value: unknown): string | undefined {
  if (Array.isArray(value)) value = value[0]
  return typeof value === 'string' ? value : undefined
}
