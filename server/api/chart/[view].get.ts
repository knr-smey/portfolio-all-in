/**
 * Chart data for /tools/chart. Passes the request on to backend-chart-api, which is not open to the
 * internet: only these three views, and only the market and timeframe, get through.
 */
const VIEWS = ['data', 'analysis', 'live']

export default defineEventHandler(async (event) => {
  const view = getRouterParam(event, 'view') ?? ''
  if (!VIEWS.includes(view)) throw createError({ statusCode: 404, statusMessage: 'Not found' })

  const { symbol, timeframe } = getQuery(event)
  const query: Record<string, string> = {}
  if (typeof symbol === 'string') query.symbol = symbol
  if (typeof timeframe === 'string') query.timeframe = timeframe

  setHeader(event, 'cache-control', 'no-store')
  try {
    // Kept as text: the 1-minute chart is over 1 MB, no need to read and rebuild it here
    const json = await $fetch<string, string>(`/api/${view}`, {
      baseURL: useRuntimeConfig(event).chartApi,
      query,
      responseType: 'text',
      timeout: 40_000, // the first analysis after a start downloads several markets
      retry: 0,
    })
    setHeader(event, 'content-type', 'application/json')
    return json
  } catch (err) {
    const status = (err as { statusCode?: number }).statusCode
    if (status === 400) throw createError({ statusCode: 400, statusMessage: 'Unknown market or timeframe' })
    throw createError({ statusCode: 503, statusMessage: 'Market data is not available right now' })
  }
})
