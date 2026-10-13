// Tiny retro "game UI" sounds made with the Web Audio API (no audio files).
// Browsers only allow sound after the visitor has clicked or pressed a key once,
// so the audio context is unlocked by app/plugins/ui-sound.client.ts.

type SoundName = 'hover' | 'click'

const STORAGE_KEY = 'ui-sound'
const VOLUME = 0.05
const HOVER_GAP_MS = 45

let ctx: AudioContext | null = null
let lastHover = 0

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

/** One short note: oscillator with a quick pitch slide and a fast fade-out. */
function note(audio: AudioContext, type: OscillatorType, from: number, to: number, start: number, length: number) {
  const osc = audio.createOscillator()
  const gain = audio.createGain()
  osc.type = type
  osc.frequency.setValueAtTime(from, start)
  osc.frequency.exponentialRampToValueAtTime(to, start + length * 0.7)
  gain.gain.setValueAtTime(0.0001, start)
  gain.gain.exponentialRampToValueAtTime(VOLUME, start + 0.005)
  gain.gain.exponentialRampToValueAtTime(0.0001, start + length)
  osc.connect(gain).connect(audio.destination)
  osc.start(start)
  osc.stop(start + length + 0.02)
}

export function useUiSound() {
  const enabled = useState<boolean>('ui-sound-enabled', () => true)

  onMounted(() => {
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
      play('click')
    }
  }

  function play(name: SoundName) {
    if (!enabled.value) return
    const audio = getContext()
    if (!audio || audio.state !== 'running') return
    const t = audio.currentTime

    if (name === 'hover') {
      const now = performance.now()
      if (now - lastHover < HOVER_GAP_MS) return
      lastHover = now
      // Short rising square-wave blip
      note(audio, 'square', 660, 990, t, 0.07)
    } else {
      // Two-note "select" arpeggio
      note(audio, 'triangle', 523, 523, t, 0.08)
      note(audio, 'square', 784, 1046, t + 0.06, 0.1)
    }
  }

  return { enabled, toggle, play }
}
