// State and API calls for the background remover (components/tools/remove-bg/).
// Talks to backend-tool-api/remove_bg.py (a small AI model on our own server): a small copy of the
// photo is uploaded, the API sends back the cut-out, which is applied here to the full-size photo.
import { removeBgText as text } from '~/data/tools/removeBg'

export const MAX_MB = 15
export const ACCEPTED = ['image/png', 'image/jpeg', 'image/webp']
// Upload size: the AI model works at 1024px, so a bigger upload would not give a better cut-out
const UPLOAD_SIZE = 1024
// Largest canvas iPhones allow (16.7 million pixels): bigger photos are scaled down to fit
const MAX_PIXELS = 16_000_000
const TIMEOUT_MS = 60_000 // photos wait their turn when several people use the tool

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

export function useBackgroundRemoval() {
  const apiUrl = useRuntimeConfig().public.toolsApi

  const status = ref<'idle' | 'working' | 'done' | 'error'>('idle')
  const error = ref('')
  const originalUrl = ref('')
  const resultUrl = ref('')
  const fileName = ref('image')
  const link = ref('')
  const linkLoading = ref(false)
  let resultBlob: Blob | null = null

  function showError(message: string) {
    error.value = message
    status.value = 'error'
  }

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
  }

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
      const cutout = await createImageBitmap(await res.blob())

      const { canvas, ctx } = drawScaled(photo, Infinity)
      // Keep the full-size photo where the cut-out is solid. Repeating it fades the photo out of the soft edges…
      ctx.globalCompositeOperation = 'destination-in'
      for (let i = 0; i < 4; i++) ctx.drawImage(cutout, 0, 0, canvas.width, canvas.height)
      // …where the cut-out goes underneath instead: its edges have no background colour left in them
      ctx.globalCompositeOperation = 'destination-over'
      ctx.drawImage(cutout, 0, 0, canvas.width, canvas.height)
      photo.close()
      cutout.close()

      resultBlob = await toBlob(canvas, 'image/png')
      resultUrl.value = URL.createObjectURL(resultBlob)
      status.value = 'done'
    } catch (err) {
      console.error('[BackgroundRemover]', err)
      showError(text.errorFailed)
    }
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

  /** Ctrl/⌘ + V anywhere on the page */
  function onPaste(e: ClipboardEvent) {
    if (status.value === 'working') return
    const item = [...(e.clipboardData?.items ?? [])].find((i) => i.type.startsWith('image/'))
    const file = item?.getAsFile()
    if (file) process(file)
  }

  /** Flattens the cut-out onto `color` (empty = keep transparency) and saves it as PNG. */
  async function download(color: string) {
    if (!resultBlob) return
    let blob = resultBlob
    if (color) {
      const bitmap = await createImageBitmap(resultBlob)
      const canvas = document.createElement('canvas')
      canvas.width = bitmap.width
      canvas.height = bitmap.height
      const ctx = canvas.getContext('2d')!
      ctx.fillStyle = color
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      ctx.drawImage(bitmap, 0, 0)
      blob = await toBlob(canvas, 'image/png')
    }
    saveBlob(blob, `${fileName.value}-no-bg.png`)
  }

  onMounted(() => window.addEventListener('paste', onPaste))
  onBeforeUnmount(() => {
    window.removeEventListener('paste', onPaste)
    revoke()
  })

  return {
    status,
    error,
    originalUrl,
    resultUrl,
    link,
    linkLoading,
    process,
    reset,
    pasteFromClipboard,
    loadFromLink,
    download,
  }
}
