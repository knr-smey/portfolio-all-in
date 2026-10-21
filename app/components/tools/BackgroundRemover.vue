<script setup lang="ts">
// Removes image backgrounds with our own Python API (backend-tool-api/remove_bg.py, OpenCV GrabCut, no AI model).
// A small copy of the photo is uploaded; the API sends back a mask, which is applied here to the full-size photo.
import { removeBgText as text } from '~/data/toolText'

type Background = keyof typeof text.backgrounds

const MAX_MB = 15
const ACCEPTED = ['image/png', 'image/jpeg', 'image/webp']
const BG_COLORS: Record<Exclude<Background, 'transparent' | 'custom'>, string> = { white: '#ffffff', black: '#000000' }
// Upload size: the API works at 640px, so 1024px keeps detail while the upload stays ~200 KB
const UPLOAD_SIZE = 1024
// Largest canvas iPhones allow (16.7 million pixels): bigger photos are scaled down to fit
const MAX_PIXELS = 16_000_000
const TIMEOUT_MS = 30_000

const apiUrl = useRuntimeConfig().public.toolsApi

const status = ref<'idle' | 'working' | 'done' | 'error'>('idle')
const error = ref('')
const dragging = ref(false)
const originalUrl = ref('')
const resultUrl = ref('')
const fileName = ref('image')
const background = ref<Background>('transparent')
const customColor = ref('#8fe3ff')
const split = ref(50)
const input = ref<HTMLInputElement | null>(null)
// Phones / tablets: show the camera option and touch wording (set after mount to match server HTML)
const isTouch = ref(false)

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
  split.value = 50
  if (input.value) input.value.value = ''
}

/** Draws the image scaled so its longest side is at most `maxSide` (and its area at most MAX_PIXELS). */
function drawScaled(image: ImageBitmap, maxSide: number) {
  const scale = Math.min(1, maxSide / Math.max(image.width, image.height), Math.sqrt(MAX_PIXELS / (image.width * image.height)))
  const canvas = document.createElement('canvas')
  canvas.width = Math.round(image.width * scale)
  canvas.height = Math.round(image.height * scale)
  const ctx = canvas.getContext('2d')!
  ctx.drawImage(image, 0, 0, canvas.width, canvas.height)
  return { canvas, ctx }
}

const toBlob = (canvas: HTMLCanvasElement, type: string, quality?: number) =>
  new Promise<Blob>((resolve, reject) => canvas.toBlob((b) => (b ? resolve(b) : reject(new Error('toBlob'))), type, quality))

async function process(file: File) {
  error.value = ''
  if (!ACCEPTED.includes(file.type)) return showError(text.errorType)
  if (file.size > MAX_MB * 1024 * 1024) return showError(text.errorSize(MAX_MB))

  revoke()
  fileName.value = file.name.replace(/\.[^.]+$/, '') || 'image'
  originalUrl.value = URL.createObjectURL(file)
  status.value = 'working'

  try {
    const photo = await createImageBitmap(file)
    const upload = await toBlob(drawScaled(photo, UPLOAD_SIZE).canvas, 'image/jpeg', 0.9)

    const res = await fetch(`${apiUrl}/remove-bg`, {
      method: 'POST',
      headers: { 'Content-Type': 'image/jpeg' },
      body: upload,
      signal: AbortSignal.timeout(TIMEOUT_MS),
    })
    if (!res.ok) throw new Error(`API ${res.status}`)
    // The mask is a PNG whose transparency is the cut-out: keep the photo only where the mask is solid
    const mask = await createImageBitmap(await res.blob())

    const { canvas, ctx } = drawScaled(photo, Infinity)
    ctx.globalCompositeOperation = 'destination-in'
    ctx.drawImage(mask, 0, 0, canvas.width, canvas.height)
    photo.close()
    mask.close()

    resultBlob = await toBlob(canvas, 'image/png')
    resultUrl.value = URL.createObjectURL(resultBlob)
    status.value = 'done'
  } catch (err) {
    console.error('[BackgroundRemover]', err)
    showError(text.errorFailed)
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

/** Paste button: read an image straight from the clipboard (needs permission in some browsers) */
async function pasteFromClipboard() {
  try {
    const items = await navigator.clipboard.read()
    for (const item of items) {
      const type = item.types.find((t) => t.startsWith('image/'))
      if (type) {
        const blob = await item.getType(type)
        return process(new File([blob], `pasted.${type.split('/')[1]}`, { type }))
      }
    }
    showError(text.clipboardEmpty)
  } catch {
    showError(text.clipboardBlocked)
  }
}

const link = ref('')
const linkLoading = ref(false)

/** Loads an image from a URL. Many sites block this (CORS), so explain how to work around it. */
async function loadFromLink() {
  const url = link.value.trim()
  if (!/^https?:\/\/\S+$/i.test(url)) return showError(text.linkInvalid)
  linkLoading.value = true
  try {
    const res = await fetch(url, { mode: 'cors' })
    if (!res.ok) throw new Error(String(res.status))
    const blob = await res.blob()
    const name = url.split('/').pop()?.split('?')[0] || 'image'
    await process(new File([blob], name, { type: blob.type }))
  } catch {
    showError(text.linkBlocked)
  } finally {
    linkLoading.value = false
  }
}

function showError(message: string) {
  error.value = message
  status.value = 'error'
}

function onPaste(e: ClipboardEvent) {
  if (status.value === 'working') return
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
    blob = await toBlob(canvas, 'image/png')
  }
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `${fileName.value}-no-bg.png`
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}

onMounted(() => {
  isTouch.value = !hasFinePointer()
  window.addEventListener('paste', onPaste)
})
onBeforeUnmount(() => {
  window.removeEventListener('paste', onPaste)
  revoke()
})
</script>

<template>
  <div class="remover">
    <!-- Upload: drop zone + other sources -->
    <div v-if="status === 'idle' || status === 'error'" class="start">
      <label
        class="drop"
        :class="{ 'is-dragging': dragging }"
        @dragover.prevent="dragging = true"
        @dragleave="dragging = false"
        @drop.prevent="onDrop"
      >
        <input ref="input" type="file" :accept="ACCEPTED.join(',')" class="visually-hidden" @change="onPick" />
        <span class="drop__icon" aria-hidden="true"><ToolIcon name="removebg" /></span>
        <span class="drop__title">{{ text.dropTitle }}</span>
        <span class="drop__hint">{{ isTouch ? text.dropHintTouch : text.dropHint }}</span>
        <span class="drop__limits">{{ text.dropLimits(MAX_MB) }}</span>
      </label>

      <section class="sources" :aria-label="text.sourcesTitle">
        <p class="eyebrow">{{ text.sourcesTitle }}</p>

        <label v-if="isTouch" class="source">
          <input type="file" accept="image/*" capture="environment" class="visually-hidden" @change="onPick" />
          <span class="source__icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l2-3h6l2 3h3v11H4z" /><circle cx="12" cy="13" r="3.5" /></svg>
          </span>
          <span class="source__text"><strong>{{ text.camera.title }}</strong><span>{{ text.camera.hint }}</span></span>
        </label>

        <label class="source">
          <input type="file" accept="image/*" class="visually-hidden" @change="onPick" />
          <span class="source__icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="3" /><circle cx="9" cy="10" r="1.6" /><path d="m21 16-5-5-8 8" /></svg>
          </span>
          <span class="source__text"><strong>{{ text.gallery.title }}</strong><span>{{ text.gallery.hint }}</span></span>
        </label>

        <button type="button" class="source" @click="pasteFromClipboard">
          <span class="source__icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="4" width="12" height="17" rx="2" /><path d="M9 4V3h6v1M9 10h6M9 14h4" /></svg>
          </span>
          <span class="source__text"><strong>{{ text.clipboard.title }}</strong><span>{{ text.clipboard.hint }}</span></span>
        </button>

        <form class="source source--link" novalidate @submit.prevent="loadFromLink">
          <span class="source__icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1" /><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1" /></svg>
          </span>
          <span class="source__text">
            <strong><label for="rmbg-link">{{ text.link.title }}</label></strong>
            <span>{{ text.link.hint }}</span>
            <span class="source__row">
              <input id="rmbg-link" v-model="link" type="url" inputmode="url" class="input source__input" :placeholder="text.link.placeholder" />
              <button type="submit" class="btn btn--small" :disabled="linkLoading">{{ text.link.load }}</button>
            </span>
          </span>
        </form>
      </section>
    </div>

    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <!-- Working -->
    <!-- Same fitted frame as the result, so the scan only sweeps over the photo -->
    <div v-if="status === 'working'" class="stage busy" role="status" aria-live="polite">
      <div class="busy__frame">
        <img :src="originalUrl" alt="" class="busy__preview" />
        <div class="busy__scan" aria-hidden="true" />
      </div>
      <div class="busy__panel">
        <p class="busy__label">{{ text.working }}</p>
      </div>
    </div>

    <!-- Result -->
    <div v-if="status === 'done'" class="result">
      <!-- The stage fills the width; the frame inside shrinks to the photo's own shape (tall, wide or square),
           so the slider line and labels always sit on the photo itself -->
      <div class="stage">
        <div
          class="compare"
          :class="{ 'is-checker': !bgColor }"
          :style="{ '--split': `${split}%`, '--matte': bgColor || 'transparent' }"
        >
          <img :src="resultUrl" :alt="text.result" class="compare__img" />
          <img :src="originalUrl" :alt="text.original" class="compare__img compare__img--original" />
          <span class="compare__line" aria-hidden="true" />
          <span class="compare__tag compare__tag--left">{{ text.original }}</span>
          <span class="compare__tag compare__tag--right">{{ text.result }}</span>
          <input v-model.number="split" type="range" min="0" max="100" class="compare__range" :aria-label="text.compareLabel" />
        </div>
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

    <p class="note">🔒 {{ text.privacy }} {{ text.bestFor }}</p>
  </div>
</template>

<style scoped>
.remover {
  display: grid;
  gap: 20px;
}

/* ---------- Upload ---------- */
.start {
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr);
  gap: 20px;
}

.sources {
  display: grid;
  align-content: start;
  gap: 10px;
}

.source {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  width: 100%;
  padding: 14px 16px;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--surface);
  text-align: left;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s;
}

.source:hover,
.source:focus-within {
  border-color: var(--accent);
  background: color-mix(in srgb, var(--accent) 5%, var(--surface));
}

.source:focus-within {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.source--link {
  cursor: default;
}

.source__icon {
  display: grid;
  flex: none;
  place-items: center;
  width: 40px;
  height: 40px;
  border-radius: 12px;
  background: var(--surface-2);
  color: var(--accent);
}

.source__text {
  display: grid;
  flex: 1;
  min-width: 0;
  gap: 2px;
}

.source__text strong {
  font-weight: 600;
}

.source__text > span {
  color: var(--muted);
  font-size: 0.85rem;
}

.source__row {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.source__input {
  min-height: 40px;
  padding: 6px 12px;
  font-size: 0.9rem;
}

@media (max-width: 819px) {
  .start {
    grid-template-columns: minmax(0, 1fr);
  }
}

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
}

/* Shrink-wraps the photo, like .compare in the result */
.busy__frame {
  position: relative;
  max-width: 100%;
  overflow: hidden;
  border-radius: 12px;
  box-shadow: 0 12px 40px var(--shadow);
}

.busy__preview {
  display: block;
  width: auto;
  height: auto;
  max-width: 100%;
  max-height: min(70vh, 640px);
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


/* ---------- Result ---------- */
.result {
  display: grid;
  gap: 20px;
}

.stage {
  display: grid;
  place-items: center;
  padding: clamp(12px, 2vw, 24px);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}

/* Shrink-wraps the photo: the same size and shape as the image */
.compare {
  position: relative;
  max-width: 100%;
  overflow: hidden;
  border-radius: 12px;
  background: var(--matte);
  box-shadow: 0 12px 40px var(--shadow);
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

/* Fits any photo: never taller than most of the screen, never wider than the page */
.compare__img {
  display: block;
  width: auto;
  height: auto;
  max-width: 100%;
  max-height: min(70vh, 640px);
}

/* Original sits exactly on top of the result and covers it up to the slider */
.compare__img--original {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  max-height: none;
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
  color: #0c0e18;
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
