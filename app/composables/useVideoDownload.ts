// State and API calls for the video downloader (components/tools/video/).
// Talks to backend-tool-api/video_dl.py:
// 1. /info shows the thumbnail, title and qualities. 2. /prepare starts the download on the server,
// polled with /progress for the progress bar. 3. The browser then gets a normal download link,
// so big videos never sit in the page's memory.
//
// Up to MAX_LINKS videos can be looked up and downloaded at once: each gets its own entry, job and
// poll loop, so they run side by side (the backend caps truly-parallel downloads; the rest queue).
import { videoText as text } from '~/data/tools/video'

export type VideoKind = keyof typeof text.formats
export type VideoStage = keyof typeof text.stages
type ErrorCode = keyof typeof text.errors

export interface VideoInfo {
  title: string
  uploader: string
  thumbnail: string
  duration: number
  platform: string
  qualities: string[]
  nativeMax: string | null // highest quality this video genuinely has; above it, downloads are upscaled
}

export interface VideoProgress {
  status: VideoStage | 'error'
  percent: number
  downloaded: number
  total: number
  speed: number
  eta: number
  error: string
  file: string
  name: string
  size: number
}

export interface VideoFile {
  url: string
  name: string
  size: number
}

export interface VideoEntry {
  id: string
  link: string
  status: 'loading' | 'ready' | 'error'
  error: string
  video: VideoInfo | null
  job: string
  progress: VideoProgress | null
  file: VideoFile | null
}

const INFO_TIMEOUT_MS = 30_000
const POLL_MS = 600
const DONE_PAUSE_MS = 700
const DEFAULT_QUALITY = '720'
const MAX_LINKS = 5
// Canonical best-to-worst order, for sorting the union of qualities across a batch's videos
const QUALITY_ORDER = ['2160', '1440', '1080', '720', '480', '360', 'best']

export function useVideoDownload() {
  const baseUrl = useRuntimeConfig().public.toolsApi
  // Every video endpoint lives under /video; file links from the API already include it
  const apiUrl = `${baseUrl}/video`

  // A shared link (?url=…) opens with that video already filled in
  const links = ref<string[]>([queryString(useRoute().query.url) ?? ''])
  const error = ref('')
  const entries = ref<VideoEntry[]>([])

  const kind = ref<VideoKind>('video')
  const quality = ref('')
  const pollTimers = new Map<string, ReturnType<typeof setTimeout>>()

  const canAddLink = computed(() => links.value.length < MAX_LINKS)
  const searching = computed(() => entries.value.some((e) => e.status === 'loading'))
  const readyEntries = computed(() => entries.value.filter((e) => e.status === 'ready' && e.video))
  // Entries that are looked up but neither downloading nor finished yet: what "download all" acts on
  const pendingEntries = computed(() => readyEntries.value.filter((e) => !e.job && !e.file))
  const anyPending = computed(() => pendingEntries.value.length > 0)

  // Union of qualities across the batch, in best-to-worst order. A quality missing from one video
  // just makes yt-dlp fall back to that video's own best match, so there's no need to intersect.
  const videoQualities = computed(() => {
    const set = new Set<string>()
    for (const e of readyEntries.value) for (const q of e.video!.qualities) if (q !== 'audio') set.add(q)
    return QUALITY_ORDER.filter((q) => set.has(q))
  })
  const hasAudio = computed(() => readyEntries.value.every((e) => e.video!.qualities.includes('audio')))

  function nativeMaxOf(entry: VideoEntry): number | null {
    const n = entry.video?.nativeMax
    return n ? Number(n) : null
  }

  // One line explaining how many of the pending videos will be upscaled at the currently picked quality
  const upscaleNote = computed(() => {
    if (kind.value === 'audio' || quality.value === 'best') return ''
    const count = pendingEntries.value.filter((e) => (nativeMaxOf(e) ?? Infinity) < Number(quality.value)).length
    return count ? text.upscaleNote(count, pendingEntries.value.length, text.quality(quality.value)) : ''
  })

  const choice = computed(() => (kind.value === 'audio' ? 'audio' : quality.value))
  const choiceLabel = computed(() =>
    kind.value === 'audio' ? text.audioLabel : `${text.quality(quality.value)} MP4`,
  )
  const downloadLabel = computed(() =>
    pendingEntries.value.length > 1
      ? text.downloadAll(pendingEntries.value.length, choiceLabel.value)
      : text.download(choiceLabel.value),
  )

  function errorMessage(err: unknown): string {
    const code = err instanceof Error ? err.message : 'failed'
    return text.errors[code as ErrorCode] ?? text.errors.failed
  }

  async function api<T>(path: string, body?: object, timeout = INFO_TIMEOUT_MS): Promise<T> {
    const res = await fetch(`${apiUrl}${path}`, {
      method: body ? 'POST' : 'GET',
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
      signal: AbortSignal.timeout(timeout),
    })
    const data = await res.json().catch(() => ({}))
    // The API's error code (e.g. "private") becomes the message key
    if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'failed')
    return data as T
  }

  function clearTimer(job: string) {
    const timer = pollTimers.get(job)
    if (timer) clearTimeout(timer)
    pollTimers.delete(job)
  }

  function addLink() {
    if (canAddLink.value) links.value.push('')
  }

  function removeLink(index: number) {
    links.value.splice(index, 1)
    if (!links.value.length) links.value.push('')
  }

  async function pasteLink(index: number) {
    try {
      links.value[index] = (await navigator.clipboard.readText()).trim()
    } catch {
      error.value = text.errors.clipboard
    }
  }

  async function fetchEntry(entry: VideoEntry) {
    if (!/^https?:\/\/\S+$/i.test(entry.link)) {
      entry.status = 'error'
      entry.error = text.errors.unsupported
      return
    }
    try {
      entry.video = await api<VideoInfo>('/info', { url: entry.link })
      entry.status = 'ready'
    } catch (err) {
      entry.status = 'error'
      entry.error = errorMessage(err)
    }
  }

  async function findVideos() {
    for (const entry of entries.value) cancelEntry(entry)
    error.value = ''
    const urls = [...new Set(links.value.map((l) => l.trim()).filter(Boolean))]
    if (!urls.length) {
      error.value = text.errors.empty
      return
    }
    entries.value = urls.map((url) => ({
      id: crypto.randomUUID(),
      link: url,
      status: 'loading',
      error: '',
      video: null,
      job: '',
      progress: null,
      file: null,
    }))
    if (entries.value.length === 1) replaceQuery({ url: entries.value[0]!.link })
    await Promise.all(entries.value.map(fetchEntry))
    if (readyEntries.value.length) {
      kind.value = 'video'
      quality.value = videoQualities.value.includes(DEFAULT_QUALITY) ? DEFAULT_QUALITY : videoQualities.value[0] ?? 'best'
    }
  }

  async function retryEntry(entry: VideoEntry) {
    entry.status = 'loading'
    entry.error = ''
    await fetchEntry(entry)
  }

  function removeEntry(id: string) {
    const entry = entries.value.find((e) => e.id === id)
    if (entry) cancelEntry(entry)
    entries.value = entries.value.filter((e) => e.id !== id)
  }

  function resetEntry(entry: VideoEntry) {
    entry.file = null
  }

  async function startEntry(entry: VideoEntry) {
    entry.error = ''
    try {
      const { job } = await api<{ job: string }>('/prepare', { url: entry.link, quality: choice.value })
      entry.job = job
      entry.progress = { status: 'waiting', percent: 0, downloaded: 0, total: 0, speed: 0, eta: 0, error: '', file: '', name: '', size: 0 }
      poll(entry)
    } catch (err) {
      entry.error = errorMessage(err)
    }
  }

  function startAll() {
    for (const entry of pendingEntries.value) startEntry(entry)
  }

  async function poll(entry: VideoEntry) {
    const job = entry.job
    try {
      const next = await api<VideoProgress>(`/progress/${job}`)
      if (entry.job !== job) return
      // Sizes are estimates at first: never let the bar move backwards
      next.percent = Math.max(next.percent, entry.progress?.percent ?? 0)
      entry.progress = next

      if (next.status === 'done') {
        // Let the bar reach 100% before swapping to the "ready" box
        await new Promise((resolve) => setTimeout(resolve, DONE_PAUSE_MS))
        if (entry.job !== job) return
        clearTimer(job)
        entry.job = ''
        entry.progress = null
        entry.file = { url: `${baseUrl}${next.file}`, name: next.name, size: next.size }
        save(entry.file)
      } else if (next.status === 'error') {
        clearTimer(job)
        entry.job = ''
        entry.progress = null
        if (next.error !== 'cancelled') entry.error = errorMessage(new Error(next.error))
      } else {
        pollTimers.set(job, setTimeout(() => poll(entry), POLL_MS))
      }
    } catch (err) {
      clearTimer(job)
      entry.job = ''
      entry.progress = null
      entry.error = errorMessage(err)
    }
  }

  /** The API sends the file as an attachment, so following the link saves it instead of leaving the page. */
  function save(file: VideoFile) {
    const a = document.createElement('a')
    a.href = file.url
    a.download = file.name
    a.click()
  }

  function cancelEntry(entry: VideoEntry) {
    const job = entry.job
    clearTimer(job)
    entry.job = ''
    entry.progress = null
    if (job) fetch(`${apiUrl}/cancel/${job}`, { method: 'POST' }).catch(() => {})
  }

  function stageOf(entry: VideoEntry): VideoStage {
    const s = entry.progress?.status
    return s === 'waiting' || s === 'processing' || s === 'done' ? s : 'downloading'
  }

  // Bar fills while downloading; waiting / finishing show a moving stripe instead
  function indeterminateOf(entry: VideoEntry): boolean {
    const p = entry.progress
    const stage = stageOf(entry)
    if (stage === 'done') return false
    return stage !== 'downloading' || (!p?.percent && !p?.total)
  }

  onMounted(() => {
    if (links.value[0]) findVideos()
  })
  onBeforeUnmount(() => entries.value.forEach(cancelEntry))

  return {
    links,
    canAddLink,
    maxLinks: MAX_LINKS,
    searching,
    error,
    entries,
    kind,
    quality,
    videoQualities,
    hasAudio,
    upscaleNote,
    choiceLabel,
    downloadLabel,
    anyPending,
    addLink,
    removeLink,
    pasteLink,
    findVideos,
    startAll,
    retryEntry,
    removeEntry,
    cancelEntry,
    resetEntry,
    stageOf,
    indeterminateOf,
  }
}
