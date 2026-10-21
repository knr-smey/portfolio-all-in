// State and API calls for the video downloader (components/tools/video/).
// Talks to backend-tool-api/video_dl.py:
// 1. /info shows the thumbnail, title and qualities. 2. /prepare starts the download on the server,
// polled with /progress for the progress bar. 3. The browser then gets a normal download link,
// so big videos never sit in the page's memory.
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

const INFO_TIMEOUT_MS = 30_000
const POLL_MS = 600
const DONE_PAUSE_MS = 700
const DEFAULT_QUALITY = '720'

export function useVideoDownload() {
  const baseUrl = useRuntimeConfig().public.toolsApi
  // Every video endpoint lives under /video; file links from the API already include it
  const apiUrl = `${baseUrl}/video`

  // A shared link (?url=…) opens with that video already filled in
  const link = ref(queryString(useRoute().query.url) ?? '')
  const status = ref<'idle' | 'loading' | 'ready' | 'error'>('idle')
  const error = ref('')
  const video = ref<VideoInfo | null>(null)

  const kind = ref<VideoKind>('video')
  const quality = ref('')
  const job = ref('')
  const progress = ref<VideoProgress | null>(null)
  const file = ref<VideoFile | null>(null)
  let pollTimer: ReturnType<typeof setTimeout> | undefined

  const videoQualities = computed(() => video.value?.qualities.filter((q) => q !== 'audio') ?? [])
  const hasAudio = computed(() => video.value?.qualities.includes('audio') ?? false)
  const choice = computed(() => (kind.value === 'audio' ? 'audio' : quality.value))
  const choiceLabel = computed(() =>
    kind.value === 'audio' ? text.audioLabel : `${text.quality(quality.value)} MP4`,
  )
  const stage = computed<VideoStage>(() => {
    const s = progress.value?.status
    return s === 'waiting' || s === 'processing' || s === 'done' ? s : 'downloading'
  })
  // Bar fills while downloading; waiting / finishing show a moving stripe instead
  const indeterminate = computed(() => {
    const p = progress.value
    if (stage.value === 'done') return false
    return stage.value !== 'downloading' || (!p?.percent && !p?.total)
  })

  function showError(code: string) {
    error.value = text.errors[code as ErrorCode] ?? text.errors.failed
    if (status.value === 'loading') status.value = 'error'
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

  function fail(err: unknown) {
    console.error('[VideoDownloader]', err)
    showError(err instanceof Error ? err.message : 'failed')
  }

  function stopPolling() {
    clearTimeout(pollTimer)
    job.value = ''
    progress.value = null
  }

  async function findVideo() {
    const url = link.value.trim()
    stopPolling()
    error.value = ''
    file.value = null
    if (!url) return showError('empty')
    if (!/^https?:\/\/\S+$/i.test(url)) return showError('unsupported')

    status.value = 'loading'
    try {
      video.value = await api<VideoInfo>('/info', { url })
      const qualities = videoQualities.value
      quality.value = qualities.includes(DEFAULT_QUALITY) ? DEFAULT_QUALITY : qualities[0] ?? 'best'
      kind.value = 'video'
      status.value = 'ready'
      replaceQuery({ url })
    } catch (err) {
      fail(err)
    }
  }

  async function startDownload() {
    if (job.value) return
    error.value = ''
    file.value = null
    try {
      const { job: id } = await api<{ job: string }>('/prepare', { url: link.value.trim(), quality: choice.value })
      job.value = id
      progress.value = { status: 'waiting', percent: 0, downloaded: 0, total: 0, speed: 0, eta: 0, error: '', file: '', name: '', size: 0 }
      poll(id)
    } catch (err) {
      fail(err)
    }
  }

  async function poll(id: string) {
    try {
      const next = await api<VideoProgress>(`/progress/${id}`)
      if (job.value !== id) return
      // Sizes are estimates at first: never let the bar move backwards
      next.percent = Math.max(next.percent, progress.value?.percent ?? 0)
      progress.value = next

      if (next.status === 'done') {
        // Let the bar reach 100% before swapping to the "ready" box
        await new Promise((resolve) => setTimeout(resolve, DONE_PAUSE_MS))
        if (job.value !== id) return
        stopPolling()
        file.value = { url: `${baseUrl}${next.file}`, name: next.name, size: next.size }
        save()
      } else if (next.status === 'error') {
        stopPolling()
        if (next.error !== 'cancelled') showError(next.error)
      } else {
        pollTimer = setTimeout(() => poll(id), POLL_MS)
      }
    } catch (err) {
      stopPolling()
      fail(err)
    }
  }

  /** The API sends the file as an attachment, so following the link saves it instead of leaving the page. */
  function save() {
    if (!file.value) return
    const a = document.createElement('a')
    a.href = file.value.url
    a.download = file.value.name
    a.click()
  }

  function cancel() {
    const id = job.value
    stopPolling()
    if (id) fetch(`${apiUrl}/cancel/${id}`, { method: 'POST' }).catch(() => {})
  }

  async function pasteLink() {
    try {
      link.value = (await navigator.clipboard.readText()).trim()
      if (link.value) findVideo()
    } catch {
      showError('clipboard')
    }
  }

  onMounted(() => {
    if (link.value) findVideo()
  })
  onBeforeUnmount(cancel)

  return {
    link,
    status,
    error,
    video,
    kind,
    quality,
    job,
    progress,
    file,
    videoQualities,
    hasAudio,
    choiceLabel,
    stage,
    indeterminate,
    findVideo,
    startDownload,
    cancel,
    pasteLink,
  }
}
