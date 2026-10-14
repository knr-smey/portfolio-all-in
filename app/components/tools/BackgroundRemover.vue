<script setup lang="ts">
// Removes image backgrounds fully in the browser with @imgly/background-removal (ONNX + WASM/WebGPU).
// The library is loaded only when the visitor picks an image, so it never slows down other pages.
import { removeBgText as text } from '~/data/toolText'

type Background = keyof typeof text.backgrounds

const MAX_MB = 15
const ACCEPTED = ['image/png', 'image/jpeg', 'image/webp']
const BG_COLORS: Record<Exclude<Background, 'transparent' | 'custom'>, string> = { white: '#ffffff', black: '#000000' }

const status = ref<'idle' | 'loading' | 'working' | 'done' | 'error'>('idle')
const error = ref('')
const progress = ref(0)
const dragging = ref(false)
const originalUrl = ref('')
const resultUrl = ref('')
const fileName = ref('image')
const background = ref<Background>('transparent')
const customColor = ref('#8fe3ff')
const split = ref(50)
const input = ref<HTMLInputElement | null>(null)

let resultBlob: Blob | null = null

const bgColor = computed(() => {
  if (background.value === 'transparent') return ''
  if (background.value === 'custom') return customColor.value
  return BG_COLORS[background.value]
})

function revoke() {
  if (originalUrl.value) URL.revokeObjectURL(originalUrl.value)
  if (resultUrl.value) URL.revokeObjectURL(resultUrl.value)
  originalUrl.value = ''
  resultUrl.value = ''
  resultBlob = null
}

function reset() {
  revoke()
  status.value = 'idle'
  error.value = ''
  progress.value = 0
  split.value = 50
  if (input.value) input.value.value = ''
}

async function process(file: File) {
  error.value = ''
  if (!ACCEPTED.includes(file.type)) {
    error.value = text.errorType
    status.value = 'error'
    return
  }
  if (file.size > MAX_MB * 1024 * 1024) {
    error.value = text.errorSize(MAX_MB)
    status.value = 'error'
    return
  }

  revoke()
  fileName.value = file.name.replace(/\.[^.]+$/, '') || 'image'
  originalUrl.value = URL.createObjectURL(file)
  status.value = 'loading'
  progress.value = 0

  try {
    const { removeBackground } = await import('@imgly/background-removal')
    // Smaller model on phones / low-memory devices, the more accurate one elsewhere
    const lowEnd = window.innerWidth < 820 || ((navigator as { deviceMemory?: number }).deviceMemory ?? 8) <= 4
    const run = (device: 'gpu' | 'cpu') =>
      removeBackground(file, {
        model: lowEnd ? 'isnet_quint8' : 'isnet_fp16',
        device,
        output: { format: 'image/png' },
        progress: (key: string, current: number, total: number) => {
          if (key.startsWith('fetch') && total) {
            status.value = 'loading'
            progress.value = Math.round((current / total) * 100)
          } else if (key.startsWith('compute')) {
            status.value = 'working'
          }
        },
      })

    let blob: Blob
    try {
      blob = await run('gpu' in navigator ? 'gpu' : 'cpu')
    } catch {
      // WebGPU can be listed but unusable on some machines: fall back to CPU
      blob = await run('cpu')
    }

    resultBlob = blob
    resultUrl.value = URL.createObjectURL(blob)
    status.value = 'done'
  } catch (err) {
    console.error('[BackgroundRemover]', err)
    error.value = text.errorFailed
    status.value = 'error'
  }
}

function onPick(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (file) process(file)
}

function onDrop(e: DragEvent) {
  dragging.value = false
  const file = e.dataTransfer?.files?.[0]
  if (file) process(file)
}

function onPaste(e: ClipboardEvent) {
  if (status.value === 'loading' || status.value === 'working') return
  const item = [...(e.clipboardData?.items ?? [])].find((i) => i.type.startsWith('image/'))
  const file = item?.getAsFile()
  if (file) process(file)
}

/** Flattens the cut-out onto the chosen colour (or keeps transparency) and saves it as PNG. */
async function download() {
  if (!resultBlob) return
  let blob = resultBlob
  if (bgColor.value) {
    const bitmap = await createImageBitmap(resultBlob)
    const canvas = document.createElement('canvas')
    canvas.width = bitmap.width
    canvas.height = bitmap.height
    const ctx = canvas.getContext('2d')!
    ctx.fillStyle = bgColor.value
    ctx.fillRect(0, 0, canvas.width, canvas.height)
    ctx.drawImage(bitmap, 0, 0)
    blob = await new Promise<Blob>((resolve) => canvas.toBlob((b) => resolve(b!), 'image/png'))
  }
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `${fileName.value}-no-bg.png`
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}

onMounted(() => window.addEventListener('paste', onPaste))
onBeforeUnmount(() => {
  window.removeEventListener('paste', onPaste)
  revoke()
})
</script>

<template>
  <div class="remover">
    <!-- Upload -->
    <label
      v-if="status === 'idle' || status === 'error'"
      class="drop"
      :class="{ 'is-dragging': dragging }"
      @dragover.prevent="dragging = true"
      @dragleave="dragging = false"
      @drop.prevent="onDrop"
    >
      <input ref="input" type="file" :accept="ACCEPTED.join(',')" class="visually-hidden" @change="onPick" />
      <span class="drop__icon" aria-hidden="true"><ToolIcon name="removebg" /></span>
      <span class="drop__title">{{ text.dropTitle }}</span>
      <span class="drop__hint">{{ text.dropHint }}</span>
      <span class="drop__limits">{{ text.dropLimits(MAX_MB) }}</span>
    </label>

    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <!-- Working -->
    <div v-if="status === 'loading' || status === 'working'" class="busy" role="status" aria-live="polite">
      <img :src="originalUrl" alt="" class="busy__preview" />
      <div class="busy__scan" aria-hidden="true" />
      <div class="busy__panel">
        <p class="busy__label">{{ status === 'loading' ? text.downloading : text.working }}</p>
        <span v-if="status === 'loading'" class="busy__bar"><span :style="{ transform: `scaleX(${progress / 100})` }" /></span>
        <span v-if="status === 'loading'" class="busy__pct">{{ progress }}%</span>
      </div>
    </div>

    <!-- Result -->
    <div v-if="status === 'done'" class="result">
      <div
        class="compare"
        :class="{ 'is-checker': !bgColor }"
        :style="{ '--split': `${split}%`, '--bg': bgColor || 'transparent' }"
      >
        <img :src="resultUrl" :alt="text.result" class="compare__img" />
        <img :src="originalUrl" :alt="text.original" class="compare__img compare__img--original" />
        <span class="compare__line" aria-hidden="true" />
        <span class="compare__tag compare__tag--left">{{ text.original }}</span>
        <span class="compare__tag compare__tag--right">{{ text.result }}</span>
        <input v-model.number="split" type="range" min="0" max="100" class="compare__range" :aria-label="text.compareLabel" />
      </div>

      <div class="controls">
        <fieldset class="field bgs">
          <legend>{{ text.backgroundLabel }}</legend>
          <div class="bgs__options">
            <label v-for="(label, key) in text.backgrounds" :key="key" class="bg-option">
              <input v-model="background" type="radio" name="bg" :value="key" class="visually-hidden" />
              <span class="bg-option__swatch" :class="`is-${key}`" :style="key === 'custom' ? { background: customColor } : undefined" />
              {{ label }}
            </label>
            <input
              v-if="background === 'custom'"
              v-model="customColor"
              type="color"
              class="bgs__picker"
              :aria-label="text.customColorLabel"
            />
          </div>
        </fieldset>

        <div class="actions">
          <button type="button" class="btn btn--primary" @click="download">{{ text.download }} ↓</button>
          <button type="button" class="btn" @click="reset">{{ text.another }}</button>
        </div>
      </div>
    </div>

    <p class="note">🔒 {{ text.privacy }} {{ text.firstRun }}</p>
  </div>
</template>

<style scoped>
.remover {
  display: grid;
  gap: 20px;
}

/* ---------- Upload ---------- */
.drop {
  display: grid;
  justify-items: center;
  gap: 8px;
  padding: clamp(40px, 8vw, 80px) 24px;
  border: 2px dashed var(--line);
  border-radius: var(--radius);
  background: var(--surface);
  text-align: center;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s;
}

.drop:hover,
.drop.is-dragging {
  border-color: var(--accent);
  background: color-mix(in srgb, var(--accent) 6%, var(--surface));
}

.drop:focus-within {
  outline: 2px solid var(--accent);
  outline-offset: 3px;
}

.drop__icon {
  display: grid;
  place-items: center;
  width: 64px;
  height: 64px;
  margin-bottom: 8px;
  border-radius: 18px;
  background: var(--surface-2);
  color: var(--accent);
}

.drop__title {
  font-family: var(--font-display);
  font-size: 1.3rem;
  font-weight: 600;
}

.drop__hint {
  color: var(--muted);
}

.drop__limits {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--muted);
}

.error {
  color: var(--danger);
}

/* ---------- Working ---------- */
.busy {
  position: relative;
  display: grid;
  place-items: center;
  overflow: hidden;
  min-height: 320px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}

.busy__preview {
  max-height: 520px;
  width: auto;
  opacity: 0.35;
  filter: grayscale(0.4);
}

/* A light band sweeping over the photo while the AI works */
.busy__scan {
  position: absolute;
  inset: 0;
  background: linear-gradient(to bottom, transparent, color-mix(in srgb, var(--accent) 35%, transparent), transparent);
  background-size: 100% 30%;
  background-repeat: no-repeat;
  animation: scan 1.6s ease-in-out infinite;
}

@keyframes scan {
  from {
    background-position: 0 -30%;
  }
  to {
    background-position: 0 130%;
  }
}

.busy__panel {
  position: absolute;
  display: grid;
  justify-items: center;
  gap: 10px;
  padding: 18px 24px;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--glass);
  backdrop-filter: blur(10px);
}

.busy__label {
  font-weight: 600;
}

.busy__bar {
  width: 220px;
  height: 4px;
  overflow: hidden;
  border-radius: 4px;
  background: var(--line);
}

.busy__bar span {
  display: block;
  height: 100%;
  background: var(--accent);
  transform-origin: left;
  transition: transform 0.2s;
}

.busy__pct {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--muted);
}

/* ---------- Result ---------- */
.result {
  display: grid;
  gap: 20px;
}

.compare {
  position: relative;
  display: grid;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--bg);
  user-select: none;
}

.compare.is-checker {
  background-color: #fff;
  background-image:
    linear-gradient(45deg, #e6e6ee 25%, transparent 25%),
    linear-gradient(-45deg, #e6e6ee 25%, transparent 25%),
    linear-gradient(45deg, transparent 75%, #e6e6ee 75%),
    linear-gradient(-45deg, transparent 75%, #e6e6ee 75%);
  background-size: 20px 20px;
  background-position: 0 0, 0 10px, 10px -10px, -10px 0;
}

.compare:not(.is-checker) {
  background: var(--bg);
}

.compare__img {
  grid-area: 1 / 1;
  justify-self: center;
  max-height: 560px;
  width: auto;
  max-width: 100%;
}

/* Result shows the chosen background colour behind the cut-out */
.compare:not(.is-checker) .compare__img:not(.compare__img--original) {
  background: var(--bg);
}

/* Original covers the left part of the image, up to the slider */
.compare__img--original {
  clip-path: inset(0 calc(100% - var(--split)) 0 0);
}

.compare__line {
  position: absolute;
  top: 0;
  bottom: 0;
  left: var(--split);
  width: 2px;
  background: var(--accent);
  box-shadow: 0 0 12px color-mix(in srgb, var(--accent) 60%, transparent);
  pointer-events: none;
}

.compare__line::after {
  content: '⇆';
  position: absolute;
  top: 50%;
  left: 50%;
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--accent);
  color: var(--bg);
  font-size: 1rem;
  transform: translate(-50%, -50%);
}

.compare__tag {
  position: absolute;
  top: 12px;
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  background: rgb(12 14 24 / 0.7);
  color: #fff;
  font-family: var(--font-mono);
  font-size: 0.75rem;
  pointer-events: none;
}

.compare__tag--left {
  left: 12px;
}

.compare__tag--right {
  right: 12px;
}

/* Invisible slider stretched over the image: drag anywhere to compare */
.compare__range {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  margin: 0;
  opacity: 0;
  cursor: ew-resize;
}

.compare__range:focus-visible + .compare__line,
.compare:has(.compare__range:focus-visible) {
  outline: 2px solid var(--accent);
}

.controls {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  justify-content: space-between;
  gap: 20px;
}

.bgs {
  padding: 0;
  border: 0;
}

.bgs__options {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.bg-option {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 40px;
  padding: 6px 14px 6px 6px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface);
  font-family: var(--font-body) !important;
  font-size: 0.9rem !important;
  color: var(--fg) !important;
  cursor: pointer;
}

.bg-option:has(input:checked) {
  border-color: var(--accent);
  box-shadow: 0 0 0 1px var(--accent);
}

.bg-option:has(input:focus-visible) {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.bg-option__swatch {
  width: 26px;
  height: 26px;
  border: 1px solid var(--line);
  border-radius: 50%;
}

.bg-option__swatch.is-transparent {
  background: repeating-conic-gradient(#d9d9e3 0 25%, #fff 0 50%) 0 0 / 10px 10px;
}

.bg-option__swatch.is-white {
  background: #fff;
}

.bg-option__swatch.is-black {
  background: #000;
}

.bgs__picker {
  width: 40px;
  height: 40px;
  padding: 3px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--surface-2);
  cursor: pointer;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.note {
  color: var(--muted);
  font-size: 0.9rem;
}

@media (prefers-reduced-motion: reduce) {
  .busy__scan {
    animation: none;
  }
}
</style>
