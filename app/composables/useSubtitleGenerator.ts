// State for the subtitle generator (components/tools/subtitle/).
//
// UI-first build: there's no backend yet (see the subtitle-generator design discussion for the
// planned pipeline — extract audio, facebook/mms-1b-all for transcription, a translation model per
// target language). generate() below fakes that pipeline with timed delays and placeholder cues so
// the editor layout — preview, multi-language timeline, per-language .srt export — can be built and
// tried now. Swapping generate()'s body for real /subtitle/prepare + /progress calls (same job/poll
// pattern as useVideoDownload.ts) is the only thing that changes once the backend exists.
import { subtitleLanguages, subtitleText as text } from '~/data/tools/subtitle'

export const SUBTITLE_MAX_MB = 300
const ACCEPTED = ['video/mp4', 'video/quicktime', 'video/webm']
const STAGE_DELAY_MS = 700

export interface SubtitleCue {
  start: number // seconds
  end: number
  text: string
}

export type Track = Record<string, SubtitleCue[]> // language code -> cues

export function useSubtitleGenerator() {
  const file = ref<File | null>(null)
  const videoUrl = ref('')
  const duration = ref(0)
  const currentTime = ref(0)
  const error = ref('')

  const sourceLang = ref('khm')
  const targetLangs = ref<string[]>(['khm'])
  const status = ref<'idle' | 'generating' | 'done'>('idle')
  const stageLabel = ref('')
  const tracks = ref<Track>({})
  const activeTrack = ref('khm')

  const languageLabel = (code: string) => subtitleLanguages.find((l) => l.code === code)?.label ?? code
  const hasFile = computed(() => !!file.value)
  const cueCount = computed(() => tracks.value[activeTrack.value]?.length ?? 0)

  function pickFile(f: File) {
    if (!ACCEPTED.includes(f.type)) return (error.value = text.errors.type)
    if (f.size > SUBTITLE_MAX_MB * 1024 * 1024) return (error.value = text.errors.size(SUBTITLE_MAX_MB))
    reset()
    error.value = ''
    file.value = f
    videoUrl.value = URL.createObjectURL(f)
  }

  function onLoadedMetadata(seconds: number) {
    duration.value = seconds
  }

  function toggleTarget(code: string) {
    targetLangs.value = targetLangs.value.includes(code)
      ? targetLangs.value.filter((c) => c !== code)
      : [...targetLangs.value, code]
  }

  function sleep(ms: number) {
    return new Promise((resolve) => setTimeout(resolve, ms))
  }

  // Spreads placeholder cues evenly across the video so the timeline has something to show.
  function demoCues(lang: string): SubtitleCue[] {
    const span = duration.value || 30
    const step = Math.max(2.5, span / 10)
    const cues: SubtitleCue[] = []
    for (let t = 0; t + step < span; t += step) {
      const n = cues.length + 1
      cues.push({ start: t, end: t + step * 0.85, text: `${languageLabel(lang)} sample caption ${n}` })
    }
    return cues
  }

  async function generate() {
    if (!file.value || status.value === 'generating') return
    status.value = 'generating'
    tracks.value = {}

    stageLabel.value = text.stages.audio
    await sleep(STAGE_DELAY_MS)

    stageLabel.value = text.stages.transcribe(languageLabel(sourceLang.value))
    await sleep(STAGE_DELAY_MS)
    tracks.value = { ...tracks.value, [sourceLang.value]: demoCues(sourceLang.value) }
    activeTrack.value = sourceLang.value

    for (const lang of targetLangs.value) {
      if (lang === sourceLang.value) continue
      stageLabel.value = text.stages.translate(languageLabel(lang))
      await sleep(STAGE_DELAY_MS)
      tracks.value = { ...tracks.value, [lang]: demoCues(lang) }
    }

    stageLabel.value = text.stages.done
    status.value = 'done'
  }

  function timestamp(seconds: number): string {
    const h = Math.floor(seconds / 3600)
    const m = Math.floor((seconds % 3600) / 60)
    const s = Math.floor(seconds % 60)
    const ms = Math.round((seconds - Math.floor(seconds)) * 1000)
    const pad = (n: number, len = 2) => String(n).padStart(len, '0')
    return `${pad(h)}:${pad(m)}:${pad(s)},${pad(ms, 3)}`
  }

  function toSrt(lang: string): string {
    const cues = tracks.value[lang] ?? []
    return cues
      .map((cue, i) => `${i + 1}\n${timestamp(cue.start)} --> ${timestamp(cue.end)}\n${cue.text}\n`)
      .join('\n')
  }

  function downloadSrt(lang: string) {
    const blob = new Blob([toSrt(lang)], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${file.value?.name.replace(/\.[^.]+$/, '') ?? 'subtitles'}.${lang}.srt`
    a.click()
    URL.revokeObjectURL(url)
  }

  function seekTo(seconds: number) {
    currentTime.value = seconds
  }

  function reset() {
    if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)
    file.value = null
    videoUrl.value = ''
    duration.value = 0
    currentTime.value = 0
    status.value = 'idle'
    stageLabel.value = ''
    tracks.value = {}
  }

  onBeforeUnmount(() => {
    if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)
  })

  return {
    file,
    videoUrl,
    duration,
    currentTime,
    error,
    sourceLang,
    targetLangs,
    status,
    stageLabel,
    tracks,
    activeTrack,
    hasFile,
    cueCount,
    languageLabel,
    pickFile,
    onLoadedMetadata,
    toggleTarget,
    generate,
    downloadSrt,
    seekTo,
    reset,
  }
}
