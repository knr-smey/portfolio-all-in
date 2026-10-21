<script setup lang="ts">
// Downloads videos from TikTok, YouTube and Facebook with our own Python API (backend-tool-api/video_dl.py, yt-dlp).
// 1. /info shows the thumbnail, title and qualities. 2. /prepare starts the download on the server,
// polled with /progress for the progress bar. 3. The browser then gets a normal download link,
// so big videos never sit in the page's memory.
import { videoText as text } from '~/data/toolText'

type ErrorCode = keyof typeof text.errors
type Kind = keyof typeof text.formats
type Stage = keyof typeof text.stages

interface VideoInfo {
  title: string
  uploader: string
  thumbnail: string
  duration: number
  platform: string
  qualities: string[]
}

interface Progress {
  status: Stage | 'done' | 'error'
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

const INFO_TIMEOUT_MS = 30_000
const POLL_MS = 600
const DONE_PAUSE_MS = 700
const DEFAULT_QUALITY = '720'

const baseUrl = useRuntimeConfig().public.toolsApi
// Every video endpoint lives under /video; file links from the API already include it
const apiUrl = `${baseUrl}/video`

// A shared link (?url=…) opens with that video already filled in
const query = useRoute().query
const link = ref(queryString(query.url) ?? '')
const status = ref<'idle' | 'loading' | 'ready' | 'error'>('idle')
const error = ref('')
const video = ref<VideoInfo | null>(null)
const thumbFailed = ref(false)

const kind = ref<Kind>('video')
const quality = ref('')
const job = ref('')
const progress = ref<Progress | null>(null)
const file = ref<{ url: string; name: string; size: number } | null>(null)
let pollTimer: ReturnType<typeof setTimeout> | undefined

const videoQualities = computed(() => video.value?.qualities.filter((q) => q !== 'audio') ?? [])
const hasAudio = computed(() => video.value?.qualities.includes('audio') ?? false)
const choice = computed(() => (kind.value === 'audio' ? 'audio' : quality.value))
const choiceLabel = computed(() =>
  kind.value === 'audio' ? text.audioLabel : `${text.quality(quality.value)} MP4`,
)
const stage = computed(() => {
  const s = progress.value?.status
  return s === 'waiting' || s === 'processing' || s === 'done' ? s : 'downloading'
})
// Bar fills while downloading; waiting / finishing show a moving stripe instead
const indeterminate = computed(() => {
  const p = progress.value
  if (stage.value === 'done') return false
  return stage.value !== 'downloading' || (!p?.percent && !p?.total)
})
// Size / speed / time left, with a dash until the server knows the value
const stats = computed(() => {
  const p = progress.value
  const live = p && stage.value === 'downloading'
  return [
    { label: text.stats.size, value: live && p.total ? text.sizeOf(formatBytes(p.downloaded), formatBytes(p.total)) : '—' },
    { label: text.stats.speed, value: live && p.speed ? text.speed(formatBytes(p.speed)) : '—' },
    { label: text.stats.left, value: live && p.eta ? formatDuration(p.eta) : '—' },
  ]
})
// Ring on the thumbnail: circumference of r=26 → 163.4
const RING = 2 * Math.PI * 26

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
  thumbFailed.value = false
  try {
    video.value = await api<VideoInfo>('/info', { url })
    const qualities = videoQualities.value
    quality.value = qualities.includes(DEFAULT_QUALITY) ? DEFAULT_QUALITY : qualities[0] ?? 'best'
    kind.value = 'video'
    status.value = 'ready'
    replaceQuery({ url })
  } catch (err) {
    console.error('[VideoDownloader]', err)
    showError(err instanceof Error ? err.message : 'failed')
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
    console.error('[VideoDownloader]', err)
    showError(err instanceof Error ? err.message : 'failed')
  }
}

async function poll(id: string) {
  try {
    const next = await api<Progress>(`/progress/${id}`)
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
    console.error('[VideoDownloader]', err)
    stopPolling()
    showError(err instanceof Error ? err.message : 'failed')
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

function formatDuration(seconds: number) {
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = String(seconds % 60).padStart(2, '0')
  return h ? `${h}:${String(m).padStart(2, '0')}:${s}` : `${m}:${s}`
}

function formatBytes(bytes: number) {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`
  return `${(bytes / 1024 / 1024).toFixed(bytes < 100 * 1024 * 1024 ? 1 : 0)} MB`
}

onMounted(() => {
  if (link.value) findVideo()
})
onBeforeUnmount(cancel)
</script>

<template>
  <div class="downloader">
    <form class="search" novalidate @submit.prevent="findVideo">
      <label for="video-link" class="visually-hidden">{{ text.linkLabel }}</label>
      <span class="search__icon" aria-hidden="true"><ToolIcon name="video" /></span>
      <input
        id="video-link"
        v-model="link"
        type="url"
        inputmode="url"
        autocomplete="off"
        class="search__input"
        :placeholder="text.placeholder"
        :disabled="status === 'loading'"
      />
      <span class="search__actions">
        <button type="button" class="btn btn--small" :disabled="status === 'loading'" @click="pasteLink">
          {{ text.paste }}
        </button>
        <button type="submit" class="btn btn--small btn--primary" :disabled="status === 'loading'">
          {{ text.submit }}
        </button>
      </span>
    </form>

    <p class="platforms">
      <span class="eyebrow">{{ text.supported }}</span>
      <span v-for="name in text.platforms" :key="name" class="platform">{{ name }}</span>
    </p>

    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <div v-if="status === 'loading'" class="card" role="status" aria-live="polite">
      <span class="media media--skeleton" />
      <div class="details">
        <span class="skeleton skeleton--short" />
        <span class="skeleton" />
        <p class="muted">{{ text.loading }}</p>
      </div>
    </div>

    <article v-if="status === 'ready' && video" class="card">
      <!-- Blurred copy fills the frame, so tall TikToks and square covers don't get black bars -->
      <div class="media" :class="{ 'is-busy': job }">
        <template v-if="video.thumbnail && !thumbFailed">
          <img :src="video.thumbnail" alt="" referrerpolicy="no-referrer" class="media__backdrop" aria-hidden="true" />
          <img
            :src="video.thumbnail"
            :alt="text.thumbnailAlt(video.title)"
            referrerpolicy="no-referrer"
            class="media__img"
            @error="thumbFailed = true"
          />
        </template>
        <span v-else class="media__fallback" aria-hidden="true"><ToolIcon name="video" /></span>
        <span v-if="video.duration" class="media__time">{{ formatDuration(video.duration) }}</span>
        <span v-if="job && progress" class="ring" :class="{ 'is-indeterminate': indeterminate }" aria-hidden="true">
          <svg viewBox="0 0 60 60" width="64" height="64">
            <circle cx="30" cy="30" r="26" class="ring__track" />
            <circle
              cx="30"
              cy="30"
              r="26"
              class="ring__fill"
              :stroke-dasharray="RING"
              :stroke-dashoffset="indeterminate ? RING * 0.7 : RING * (1 - progress.percent / 100)"
            />
          </svg>
          <span v-if="!indeterminate" class="ring__label">{{ progress.percent }}%</span>
        </span>
      </div>

      <div class="details">
        <p class="meta">
          <span class="meta__platform">{{ video.platform }}</span>
          <span v-if="video.uploader" class="meta__by">{{ video.uploader }}</span>
        </p>
        <h2 class="title" :title="video.title">{{ video.title }}</h2>

        <!-- Choose -->
        <div v-if="!job && !file" class="picker">
          <fieldset v-if="hasAudio" class="group">
            <legend class="eyebrow">{{ text.formatLabel }}</legend>
            <div class="tabs">
              <label v-for="(label, key) in text.formats" :key="key" class="tab">
                <input v-model="kind" type="radio" name="video-kind" :value="key" class="visually-hidden" />
                {{ label }}
              </label>
            </div>
          </fieldset>

          <fieldset v-if="kind === 'video'" class="group">
            <legend class="eyebrow">{{ text.qualityLabel }}</legend>
            <div class="pills">
              <label v-for="q in videoQualities" :key="q" class="pill">
                <input v-model="quality" type="radio" name="video-quality" :value="q" class="visually-hidden" />
                {{ text.quality(q) }}
                <span v-if="text.badges[q]" class="pill__badge">{{ text.badges[q] }}</span>
              </label>
            </div>
            <p v-if="Number(quality) > 1080" class="muted">{{ text.highResNote }}</p>
          </fieldset>
          <p v-else class="muted">{{ text.audioInfo }}</p>

          <button type="button" class="btn btn--primary go" @click="startDownload">
            {{ text.download(choiceLabel) }}
            <span aria-hidden="true">↓</span>
          </button>
        </div>

        <!-- Progress -->
        <div v-else-if="job && progress" class="progress" role="status" aria-live="polite">
          <div class="progress__head">
            <span class="progress__stage">
              <span class="progress__dot" aria-hidden="true" />
              {{ text.stages[stage] }}
            </span>
            <span class="progress__percent">{{ indeterminate ? '' : `${progress.percent}%` }}</span>
          </div>
          <div
            class="bar"
            :class="{ 'is-indeterminate': indeterminate }"
            role="progressbar"
            :aria-label="text.progressLabel"
            aria-valuemin="0"
            aria-valuemax="100"
            :aria-valuenow="indeterminate ? undefined : progress.percent"
          >
            <span class="bar__fill" :style="indeterminate ? undefined : { width: `${progress.percent}%` }" />
          </div>
          <dl class="stats">
            <div v-for="s in stats" :key="s.label" class="stat">
              <dt>{{ s.label }}</dt>
              <dd>{{ s.value }}</dd>
            </div>
          </dl>
          <div class="progress__foot">
            <span class="progress__choice">{{ choiceLabel }}</span>
            <button type="button" class="cancel" @click="cancel">✕ {{ text.cancel }}</button>
          </div>
        </div>

        <!-- Done -->
        <div v-else-if="file" class="done" role="status">
          <span class="done__check" aria-hidden="true">✓</span>
          <div class="done__text">
            <strong>{{ text.doneTitle }}</strong>
            <span class="muted">{{ text.doneHint }}</span>
            <span class="done__file">{{ file.name }} · {{ formatBytes(file.size) }}</span>
          </div>
          <div class="done__actions">
            <a :href="file.url" :download="file.name" class="btn btn--small btn--primary">{{ text.saveAgain }} ↓</a>
            <button type="button" class="btn btn--small" @click="file = null">{{ text.otherFormat }}</button>
          </div>
        </div>
      </div>
    </article>

    <p class="note">🔒 {{ text.note }}</p>
  </div>
</template>

<style scoped>
.downloader {
  display: grid;
  gap: 20px;
}

.muted {
  color: var(--muted);
  font-size: 0.9rem;
}

/* ---------- Link box ---------- */
.search {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  padding: 10px 10px 10px 16px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
  transition: border-color 0.2s;
}

.search:focus-within {
  border-color: var(--accent);
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.search__icon {
  display: grid;
  flex: none;
  color: var(--accent);
}

.search__input {
  flex: 1 1 200px;
  min-width: 0;
  min-height: 44px;
  border: 0;
  background: transparent;
  color: var(--fg);
  font: inherit;
  outline: none;
}

.search__input::placeholder {
  color: var(--muted);
}

.search__actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}

.platforms {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.platform {
  padding: 4px 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

.error {
  color: var(--danger);
}

/* ---------- Video card ---------- */
.card {
  display: grid;
  grid-template-columns: minmax(0, 5fr) minmax(0, 6fr);
  align-items: start;
  gap: clamp(20px, 3vw, 36px);
  padding: clamp(14px, 2vw, 24px);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}

.media {
  position: relative;
  display: block;
  overflow: hidden;
  aspect-ratio: 16 / 10;
  border-radius: 14px;
  background: var(--surface-2);
  isolation: isolate;
}

.media__backdrop {
  position: absolute;
  inset: -10%;
  z-index: -1;
  width: 120%;
  height: 120%;
  object-fit: cover;
  filter: blur(28px) saturate(1.2) brightness(0.7);
}

.media__img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.media__fallback {
  display: grid;
  place-items: center;
  height: 100%;
  color: var(--muted);
}

.media__time {
  position: absolute;
  right: 10px;
  bottom: 10px;
  padding: 3px 9px;
  border-radius: 8px;
  background: rgb(12 14 24 / 0.75);
  color: #fff;
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

.details {
  display: grid;
  align-content: start;
  gap: 14px;
  min-width: 0;
}

.meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  font-size: 0.85rem;
}

.meta__platform {
  padding: 3px 10px;
  border-radius: var(--radius-pill);
  background: color-mix(in srgb, var(--accent) 14%, transparent);
  color: var(--accent);
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

.meta__by {
  overflow: hidden;
  color: var(--muted);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.title {
  display: -webkit-box;
  overflow: hidden;
  font-size: clamp(1.05rem, 2vw, 1.3rem);
  font-weight: 600;
  line-height: 1.35;
  overflow-wrap: anywhere;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

/* ---------- Picker ---------- */
.picker {
  display: grid;
  gap: 16px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}

.group {
  display: grid;
  gap: 10px;
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.tabs {
  display: inline-flex;
  justify-self: start;
  gap: 4px;
  padding: 4px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface-2);
}

.tab {
  padding: 8px 16px;
  border-radius: var(--radius-pill);
  color: var(--muted);
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
}

.tab:has(input:checked) {
  background: var(--accent);
  color: var(--bg);
}

.tab:has(input:focus-visible),
.pill:has(input:focus-visible) {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.pills {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 40px;
  padding: 6px 16px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface-2);
  font-family: var(--font-mono);
  font-size: 0.85rem;
  cursor: pointer;
  transition: border-color 0.2s;
}

.pill:hover {
  border-color: color-mix(in srgb, var(--accent) 50%, var(--line));
}

.pill:has(input:checked) {
  border-color: var(--accent);
  box-shadow: 0 0 0 1px var(--accent);
  color: var(--accent);
}

.pill__badge {
  padding: 1px 5px;
  border-radius: 4px;
  background: color-mix(in srgb, var(--warm) 20%, transparent);
  color: var(--warm);
  font-size: 0.65rem;
  font-weight: 700;
}

.go {
  justify-self: start;
  gap: 10px;
}

/* ---------- Progress ---------- */
.media.is-busy .media__img {
  filter: brightness(0.45);
  transition: filter 0.3s;
}

.ring {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
}

.ring > * {
  grid-area: 1 / 1;
}

.ring svg {
  transform: rotate(-90deg);
  filter: drop-shadow(0 0 10px color-mix(in srgb, var(--accent) 50%, transparent));
}

.ring__track {
  fill: rgb(12 14 24 / 0.55);
  stroke: rgb(255 255 255 / 0.18);
  stroke-width: 4;
}

.ring__fill {
  fill: none;
  stroke: var(--accent);
  stroke-width: 4;
  stroke-linecap: round;
  transition: stroke-dashoffset 0.5s ease;
}

.ring.is-indeterminate svg {
  animation: spin 1s linear infinite;
}

.ring__label {
  color: #fff;
  font-family: var(--font-mono);
  font-size: 0.85rem;
  font-weight: 700;
}

.progress {
  display: grid;
  gap: 14px;
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: linear-gradient(160deg, color-mix(in srgb, var(--accent) 7%, var(--surface-2)), var(--surface-2));
}

.progress__head,
.progress__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.progress__stage {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
}

.progress__dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 0 0 color-mix(in srgb, var(--accent) 60%, transparent);
  animation: beat 1.4s ease-out infinite;
}

.progress__percent {
  min-width: 4ch;
  background: var(--gradient);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  font-family: var(--font-display);
  font-size: clamp(1.6rem, 4vw, 2.1rem);
  font-weight: 700;
  line-height: 1;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.bar {
  position: relative;
  overflow: hidden;
  height: 12px;
  border-radius: var(--radius-pill);
  background: color-mix(in srgb, var(--line) 70%, transparent);
  box-shadow: inset 0 1px 2px var(--shadow);
}

.bar__fill {
  position: absolute;
  inset: 0 auto 0 0;
  overflow: hidden;
  min-width: 12px;
  border-radius: inherit;
  background: var(--gradient);
  box-shadow: 0 0 14px color-mix(in srgb, var(--accent) 55%, transparent);
  transition: width 0.5s ease;
}

/* A soft light sweeping along the filled part */
.bar__fill::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, transparent, rgb(255 255 255 / 0.45), transparent);
  transform: translateX(-100%);
  animation: shine 1.6s ease-in-out infinite;
}

.bar.is-indeterminate .bar__fill {
  width: 35%;
  animation: slide 1.2s ease-in-out infinite;
}

.stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin: 0;
}

.stat {
  display: grid;
  gap: 2px;
  min-width: 0;
  padding: 10px 12px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: var(--surface);
}

.stat dt {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.65rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.stat dd {
  overflow: hidden;
  margin: 0;
  font-family: var(--font-mono);
  font-size: 0.85rem;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

.progress__choice {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.8rem;
}

.cancel {
  min-height: 36px;
  padding: 6px 14px;
  border: 1px solid transparent;
  border-radius: var(--radius-pill);
  background: transparent;
  color: var(--muted);
  font: inherit;
  font-size: 0.85rem;
  cursor: pointer;
  transition: color 0.2s, border-color 0.2s;
}

.cancel:hover {
  border-color: color-mix(in srgb, var(--danger) 50%, transparent);
  color: var(--danger);
}

.cancel:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

@keyframes slide {
  from {
    left: -35%;
  }
  to {
    left: 100%;
  }
}

@keyframes shine {
  to {
    transform: translateX(100%);
  }
}

@keyframes spin {
  from {
    transform: rotate(-90deg);
  }
  to {
    transform: rotate(270deg);
  }
}

@keyframes beat {
  70% {
    box-shadow: 0 0 0 8px transparent;
  }
  100% {
    box-shadow: 0 0 0 0 transparent;
  }
}

/* ---------- Done ---------- */
.done {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  gap: 12px 14px;
  padding: 16px;
  border: 1px solid color-mix(in srgb, var(--accent) 40%, var(--line));
  border-radius: 14px;
  background: color-mix(in srgb, var(--accent) 6%, var(--surface-2));
}

.done__check {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--accent);
  color: var(--bg);
  font-weight: 700;
}

.done__text {
  display: grid;
  gap: 2px;
  min-width: 0;
}

.done__file {
  overflow: hidden;
  font-family: var(--font-mono);
  font-size: 0.8rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.done__actions {
  display: flex;
  flex-wrap: wrap;
  grid-column: 1 / -1;
  gap: 8px;
}

/* ---------- Loading skeleton ---------- */
.media--skeleton,
.skeleton {
  animation: pulse 1.4s ease-in-out infinite;
}

.skeleton {
  display: block;
  height: 18px;
  border-radius: 6px;
  background: var(--surface-2);
}

.skeleton--short {
  width: 40%;
}

@keyframes pulse {
  50% {
    opacity: 0.5;
  }
}

.note {
  color: var(--muted);
  font-size: 0.9rem;
}

@media (max-width: 719px) {
  .card {
    grid-template-columns: minmax(0, 1fr);
  }

  .search__actions {
    width: 100%;
  }

  .search__actions .btn,
  .go {
    flex: 1;
    justify-self: stretch;
  }
}

/* Small phones: size gets its own row so "120.4 MB / 268 MB" isn't cut off */
@media (max-width: 479px) {
  .stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .stat:first-child {
    grid-column: 1 / -1;
  }
}

@media (prefers-reduced-motion: reduce) {
  .media--skeleton,
  .skeleton,
  .bar.is-indeterminate .bar__fill,
  .bar__fill::after,
  .progress__dot,
  .ring.is-indeterminate svg {
    animation: none;
  }

  .bar.is-indeterminate .bar__fill {
    left: 0;
    width: 100%;
    opacity: 0.5;
  }
}
</style>
