// Tiny retro "game UI" sounds made with the Web Audio API (no audio files).
// Browsers only allow sound after the visitor has clicked or pressed a key once,
// so the audio context is unlocked by app/plugins/ui-sound.client.ts.

export type UiSound =
  | 'hover' // nav link hover: short blip
  | 'click' // nav link click: two-note select
  | 'cardHover' // project card hover: soft low swell
  | 'toolHover' // tool card hover: soft swell, a bit higher
  | 'select' // opening a card: rising "level select"
  | 'coin' // copy actions: classic coin
  | 'success' // form sent: little fanfare
  | 'error' // form error: low buzz

const STORAGE_KEY = 'ui-sound'
const VOLUME = 0.05
// Hover sounds closer together than this are skipped
const HOVER_GAP_MS = 45

let ctx: AudioContext | null = null
let lastHover = 0

// Client-side setting shared by every component (sound is never played on the server)
const enabled = ref(true)
let loaded = false

function getContext(): AudioContext | null {
  if (typeof window === 'undefined') return null
  if (!ctx) {
    const AudioCtx = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext
    if (!AudioCtx) return null
    ctx = new AudioCtx()
  }
  return ctx
}

/** Call from a user gesture (click / key press) so the browser lets us play sound. */
export function unlockUiSound() {
  const audio = getContext()
  if (audio?.state === 'suspended') audio.resume().catch(() => {})
}

/** One short note: oscillator with an optional pitch slide and a fast fade-out. */
function note(
  audio: AudioContext,
  type: OscillatorType,
  from: number,
  to: number,
  start: number,
  length: number,
  volume = 1,
) {
  const osc = audio.createOscillator()
  const gain = audio.createGain()
  osc.type = type
  osc.frequency.setValueAtTime(from, start)
  if (to !== from) osc.frequency.exponentialRampToValueAtTime(to, start + length * 0.7)
  gain.gain.setValueAtTime(0.0001, start)
  gain.gain.exponentialRampToValueAtTime(VOLUME * volume, start + 0.008)
  gain.gain.exponentialRampToValueAtTime(0.0001, start + length)
  osc.connect(gain).connect(audio.destination)
  osc.start(start)
  osc.stop(start + length + 0.02)
}

/** Plays a UI sound if sound is on and the browser has unlocked audio. Safe to call anywhere. */
export function playUiSound(name: UiSound) {
  if (!enabled.value) return
  const audio = getContext()
  if (!audio || audio.state !== 'running') return
  const t = audio.currentTime

  if (name === 'hover' || name === 'cardHover' || name === 'toolHover') {
    const now = performance.now()
    if (now - lastHover < HOVER_GAP_MS) return
    lastHover = now
  }

  switch (name) {
    case 'hover':
      note(audio, 'square', 660, 990, t, 0.07)
      break
    case 'click':
      note(audio, 'triangle', 523, 523, t, 0.08)
      note(audio, 'square', 784, 1046, t + 0.06, 0.1)
      break
    case 'cardHover':
      note(audio, 'sine', 330, 440, t, 0.14, 0.6)
      break
    case 'toolHover':
      note(audio, 'sine', 440, 587, t, 0.14, 0.6)
      break
    case 'select':
      note(audio, 'triangle', 523, 523, t, 0.09)
      note(audio, 'triangle', 659, 659, t + 0.06, 0.09)
      note(audio, 'square', 784, 784, t + 0.12, 0.14, 0.8)
      break
    case 'coin':
      note(audio, 'square', 988, 988, t, 0.07, 0.8)
      note(audio, 'square', 1319, 1319, t + 0.07, 0.22, 0.8)
      break
    case 'success':
      note(audio, 'triangle', 523, 523, t, 0.1)
      note(audio, 'triangle', 659, 659, t + 0.09, 0.1)
      note(audio, 'triangle', 784, 784, t + 0.18, 0.1)
      note(audio, 'square', 1046, 1046, t + 0.27, 0.3, 0.8)
      break
    case 'error':
      note(audio, 'sawtooth', 180, 110, t, 0.2, 0.6)
      break
  }
}

export function useUiSound() {
  onMounted(() => {
    if (loaded) return
    loaded = true
    try {
      const saved = localStorage.getItem(STORAGE_KEY)
      if (saved !== null) enabled.value = saved === 'on'
    } catch {
      // Storage blocked (private mode etc.): keep the default
    }
  })

  function toggle() {
    enabled.value = !enabled.value
    try {
      localStorage.setItem(STORAGE_KEY, enabled.value ? 'on' : 'off')
    } catch {
      // Ignore: the choice just won't be remembered
    }
    if (enabled.value) {
      unlockUiSound()
      playUiSound('click')
    }
  }

  return { enabled, toggle, play: playUiSound }
}
