// Turns a portrait image into particle data for a THREE.BufferGeometry.

export interface FaceParticleOptions {
  /** Sample every Nth pixel. Lower = more particles (and slower). */
  step: number
  /** Portrait height in world units */
  height?: number
  /** How far bright pixels come forward (z depth) */
  depth?: number
  /** Radius of the sphere particles fly in from */
  scatterRadius?: number
}

export interface FaceParticleData {
  count: number
  /** Final face positions (xyz) */
  targets: Float32Array
  /** Random start positions inside a sphere (xyz) */
  scatter: Float32Array
  /** Particle colors (rgb, 0–1) */
  colors: Float32Array
  /** One random value 0–1 per particle */
  randoms: Float32Array
  /** Pixel brightness 0–1 (contrast-stretched), drives dot size and opacity */
  brights: Float32Array
}

// Pixels more transparent than this are skipped (the removed background).
// Dark pixels are kept on purpose: black hair and a dark suit become small, faint dots.
const MIN_ALPHA = 40
// Longest side of the photo is scaled to this many pixels before sampling
const SAMPLE_SIZE = 900
// Tone curve below 1 lifts dark tones, so detail inside dark hair (strands, fringe) becomes visible.
// 1 = no change; lower = brighter, more detailed hair but a flatter face.
const TONE_CURVE = 0.45

// true: particles use the picture's own colours (for the watercolour portrait).
// false: black-and-white ramp from DARK to LIGHT below.
const COLOR_FROM_IMAGE = true

// Colour ramp used when COLOR_FROM_IMAGE is false. Dark pixels → slate, bright pixels → white.
const DARK = hexToRgb('#4a5070')
const LIGHT = hexToRgb('#ffffff')

function hexToRgb(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16)
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255]
}

function rampColor(brightness: number): [number, number, number] {
  return [0, 1, 2].map((i) => DARK[i]! + (LIGHT[i]! - DARK[i]!) * brightness) as [number, number, number]
}

/** Value at the given fraction (0–1) of a sorted copy of the list */
function percentile(values: number[], fraction: number) {
  const sorted = [...values].sort((a, b) => a - b)
  return sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * fraction))] ?? 0
}

async function loadImage(src: string) {
  const img = new Image()
  img.decoding = 'async'
  img.src = src
  await img.decode()
  return img
}

export function useFaceParticles() {
  async function sample(src: string, options: FaceParticleOptions): Promise<FaceParticleData> {
    const { step, height = 4, depth = 0.25, scatterRadius = 8 } = options
    const img = await loadImage(src)

    // Draw into a fixed-size offscreen canvas so any photo size gives the same density
    const ratio = img.naturalWidth / img.naturalHeight
    const w = Math.round(ratio >= 1 ? SAMPLE_SIZE : SAMPLE_SIZE * ratio)
    const h = Math.round(ratio >= 1 ? SAMPLE_SIZE / ratio : SAMPLE_SIZE)
    const canvas = document.createElement('canvas')
    canvas.width = w
    canvas.height = h
    const ctx = canvas.getContext('2d', { willReadFrequently: true })
    if (!ctx) throw new Error('2D canvas not available')
    ctx.drawImage(img, 0, 0, w, h)
    const { data } = ctx.getImageData(0, 0, w, h)

    const scale = height / h
    const kept: { x: number; y: number; b: number; rgb: [number, number, number]; a: number }[] = []

    for (let y = 0; y < h; y += step) {
      for (let x = 0; x < w; x += step) {
        const i = (y * w + x) * 4
        const alpha = data[i + 3]!
        if (alpha < MIN_ALPHA) continue
        // Colour mode: strongest channel, so saturated paint (violet, teal) counts as bright.
        // Black-and-white mode: perceived brightness.
        const brightness = COLOR_FROM_IMAGE
          ? Math.max(data[i]!, data[i + 1]!, data[i + 2]!) / 255
          : (0.299 * data[i]! + 0.587 * data[i + 1]! + 0.114 * data[i + 2]!) / 255
        const rgb: [number, number, number] = [data[i]! / 255, data[i + 1]! / 255, data[i + 2]! / 255]
        kept.push({ x, y, b: brightness, rgb, a: alpha / 255 })
      }
    }

    // Stretch contrast so the darkest and brightest parts of any photo use the full range
    const lo = percentile(kept.map((p) => p.b), 0.03)
    const hi = percentile(kept.map((p) => p.b), 0.97)
    const range = Math.max(hi - lo, 0.01)

    const count = kept.length
    const targets = new Float32Array(count * 3)
    const colors = new Float32Array(count * 3)
    const brights = new Float32Array(count)
    kept.forEach((p, n) => {
      const b = Math.min(1, Math.max(0, (p.b - lo) / range)) ** TONE_CURVE
      targets.set([(p.x - w / 2) * scale, -(p.y - h / 2) * scale, b * depth - depth / 2], n * 3)
      // Soft paint edges (partly transparent pixels) give fainter dots
      const color = COLOR_FROM_IMAGE ? p.rgb : rampColor(b)
      colors.set(color.map((c) => c * p.a), n * 3)
      brights[n] = b
    })

    const scatter = new Float32Array(count * 3)
    const randoms = new Float32Array(count)
    for (let i = 0; i < count; i++) {
      // Uniform random point inside a sphere
      const u = Math.random() * 2 - 1
      const theta = Math.random() * Math.PI * 2
      const r = scatterRadius * Math.cbrt(Math.random())
      const s = Math.sqrt(1 - u * u)
      scatter[i * 3] = r * s * Math.cos(theta)
      scatter[i * 3 + 1] = r * s * Math.sin(theta)
      scatter[i * 3 + 2] = r * u
      randoms[i] = Math.random()
    }

    return { count, targets, scatter, colors, randoms, brights }
  }

  return { sample }
}
