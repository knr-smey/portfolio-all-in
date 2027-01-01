// State and API calls for the chart tool (components/tools/chart/).
// Full data (candles, signal, backtest) loads every minute. In between, the server pushes the live price,
// which moves the last candle. If that connection drops, the page asks for the price itself.
import type { Candle, ChartAnalysis, ChartData, LivePrice } from '~/types/chart'
import { chartTouch, type ChartTouch } from '~/utils/chartTouch'
import { markets, timeframes } from '~/data/tools/chart'

const LIVE_MS = 2_000
const STREAM_QUIET_MS = 5_000 // the server sends at least every 2 seconds
const DATA_MS = 60_000
const ANALYSIS_MS = 5 * 60_000
const CHOICE_KEY = 'chart-choice'

type Choice = { symbol: string; timeframe: string }

/** The market and timeframe last chosen in this browser tab. */
function readChoice(): Choice | null {
  try {
    const saved = JSON.parse(sessionStorage.getItem(CHOICE_KEY) ?? 'null')
    const known = markets.some((m) => m.symbol === saved?.symbol) && timeframes.some((t) => t.value === saved?.timeframe)
    return known ? saved : null
  } catch {
    return null // storage blocked
  }
}

function saveChoice(choice: Choice) {
  try {
    sessionStorage.setItem(CHOICE_KEY, JSON.stringify(choice))
  } catch {
    // Storage blocked: the choice just won't be remembered
  }
}

export function useMarketChart() {
  const route = useRoute()
  const router = useRouter()

  // Kept in the link, so a shared link opens the same chart
  const symbol = ref(markets.find((m) => m.symbol === route.query.market)?.symbol ?? 'BTCUSD')
  const timeframe = ref(timeframes.find((t) => t.value === route.query.timeframe)?.value ?? '1m')

  const data = shallowRef<ChartData | null>(null)
  const bar = shallowRef<Candle | null>(null) // the newest candle, moved by the live price
  const live = shallowRef<LivePrice | null>(null)
  const liveFailed = ref(false)
  const loading = ref(false)
  const failed = ref(false)

  const analysis = shallowRef<ChartAnalysis | null>(null)
  const analysisLoading = ref(false)
  const analysisFailed = ref(false)
  let analysisAt = 0

  let request = 0 // a newer request (other market or timeframe) makes older answers useless
  let reloadTimer: ReturnType<typeof setTimeout> | undefined
  let catchUps = 0
  const touch = shallowRef<ChartTouch | null>(null)
  let stopReloadAt = 0

  function checkTouch(price: LivePrice | null) {
    const snapshot = data.value
    const trade = snapshot?.signal?.active ? snapshot.chart.positions.at(-1) : undefined
    const next = chartTouch(touch.value, trade, snapshot?.candle_seconds ?? 0, price)
    if (next === touch.value) return
    touch.value = next
    stopReloadAt = Date.now()
    if (next) reloadIn(300)
  }

  // A cached response can still say OPEN. Recheck even if the price has bounced back.
  function confirmTouch() {
    if (!touch.value || loading.value || document.hidden || Date.now() - stopReloadAt < 10_000) return
    stopReloadAt = Date.now()
    reloadIn(0)
  }

  async function load() {
    const id = ++request
    clearTimeout(reloadTimer)
    reloadTimer = undefined
    loading.value = true
    try {
      const next = await $fetch<ChartData>('/api/chart/data', { query: { symbol: symbol.value, timeframe: timeframe.value } })
      if (id !== request) return
      data.value = next
      checkTouch(live.value)
      bar.value = next.chart.candles.at(-1) ?? null
      failed.value = false
      if (live.value) moveBar(live.value)
    } catch {
      if (id === request) failed.value = true
    } finally {
      if (id === request) loading.value = false
    }
  }

  function reloadIn(ms: number) {
    reloadTimer ??= setTimeout(load, ms)
  }

  /** Puts the live price into the last candle, or starts a new one. */
  function moveBar(price: LivePrice) {
    const last = data.value?.chart.candles.at(-1)
    const current = bar.value
    if (!data.value || !last || !current || price.time < current.time) return
    const length = data.value.candle_seconds

    if (price.time < current.time + length) {
      bar.value = {
        ...current,
        high: Math.max(current.high, price.high),
        low: Math.min(current.low, price.low),
        close: price.close,
      }
    } else {
      const steps = Math.floor((price.time - current.time) / length)
      bar.value = { time: current.time + steps * length, open: price.open, high: price.high, low: price.low, close: price.close }
    }

    // A candle closed: get its signal. The server can need a few seconds to have it.
    if (price.time >= last.time + length) {
      if (catchUps < 6 && !reloadTimer) reloadIn(catchUps++ ? 5_000 : 1_500)
    } else {
      catchUps = 0
    }
  }

  function showLive(price: LivePrice) {
    live.value = price
    liveFailed.value = false
    checkTouch(price)
    moveBar(price)
  }

  let stream: EventSource | undefined
  let streamAt = 0 // when the last pushed price arrived
  const streaming = () => Date.now() - streamAt < STREAM_QUIET_MS

  function closeStream() {
    stream?.close()
    stream = undefined
    streamAt = 0
  }

  function openStream() {
    closeStream()
    if (document.hidden) return
    stream = new EventSource(`/api/chart/stream?symbol=${symbol.value}`)
    stream.onmessage = (event) => {
      streamAt = Date.now()
      showLive(JSON.parse(event.data))
    }
  }

  /** Asks for the price, only while nothing is being pushed. */
  let liveBusy = false
  async function loadLive() {
    if (liveBusy || document.hidden || streaming()) return
    liveBusy = true
    const asked = symbol.value
    try {
      const price = await $fetch<LivePrice>('/api/chart/live', { query: { symbol: asked } })
      if (asked === symbol.value && !streaming()) showLive(price)
    } catch {
      if (!streaming()) liveFailed.value = true
    } finally {
      liveBusy = false
    }
  }

  async function loadAnalysis() {
    const asked = symbol.value
    const fresh = analysis.value?.symbol === asked && Date.now() - analysisAt < ANALYSIS_MS
    if (fresh || analysisLoading.value) return
    if (analysis.value?.symbol !== asked) analysis.value = null
    analysisLoading.value = true
    analysisFailed.value = false
    try {
      const next = await $fetch<ChartAnalysis>('/api/chart/analysis', { query: { symbol: asked } })
      if (asked === symbol.value) {
        analysis.value = next
        analysisAt = Date.now()
      }
    } catch {
      analysisFailed.value = true
    } finally {
      analysisLoading.value = false
      if (asked !== symbol.value) loadAnalysis() // the market changed while loading
    }
  }

  watch([symbol, timeframe], ([newSymbol], [oldSymbol]) => {
    if (newSymbol !== oldSymbol) {
      live.value = null // the old market's price must not move this chart
      openStream()
    }
    touch.value = null
    data.value = null
    bar.value = null
    catchUps = 0
    saveChoice({ symbol: symbol.value, timeframe: timeframe.value })
    router.replace({ query: { ...route.query, market: symbol.value, timeframe: timeframe.value } })
    load()
  })

  let timers: ReturnType<typeof setInterval>[] = []
  const onVisible = () => {
    if (document.hidden) return closeStream()
    openStream()
    load()
  }
  const everyMinute = () => {
    if (document.hidden) return
    load()
    // Browsers reconnect by themselves, except after an error answer (e.g. during a server update)
    if (stream?.readyState === EventSource.CLOSED) openStream()
  }
  onMounted(async () => {
    document.addEventListener('visibilitychange', onVisible)
    timers = [
      setInterval(loadLive, LIVE_MS),
      setInterval(confirmTouch, LIVE_MS),
      setInterval(everyMinute, DATA_MS),
    ]
    // A link with its own market or timeframe wins over the remembered choice
    const choice = route.query.market || route.query.timeframe ? null : readChoice()
    if (choice && (choice.symbol !== symbol.value || choice.timeframe !== timeframe.value)) {
      symbol.value = choice.symbol
      timeframe.value = choice.timeframe // the watcher above loads it
    } else {
      openStream()
      await load()
    }
    loadLive()
  })
  onBeforeUnmount(() => {
    request++
    closeStream()
    document.removeEventListener('visibilitychange', onVisible)
    clearTimeout(reloadTimer)
    timers.forEach(clearInterval)
  })

  const price = computed(() => bar.value?.close ?? null)

  return { symbol, timeframe, data, bar, price, touch, live, liveFailed, loading, failed, load, analysis, analysisLoading, analysisFailed, loadAnalysis }
}
