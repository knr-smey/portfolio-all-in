// Draws the white outline (and a very soft shadow, so it also shows on the light theme) into the hero photo.
// Run it again after changing public/images/hero-photo.webp: node scripts/hero-outline.mjs
import sharp from 'sharp'

const SOURCE = 'public/images/hero-photo.webp'
const OUTPUT = 'public/images/hero-photo-outline.webp'
const STROKE = 8 // px in the 760px wide photo, about half that on screen
const PAD = 24 // room for the outline and shadow; none at the bottom, where the photo fades out

const photo = await sharp(SOURCE)
  .ensureAlpha()
  .extend({ top: PAD, left: PAD, right: PAD, background: { r: 0, g: 0, b: 0, alpha: 0 } })
  .png()
  .toBuffer()
const { width, height } = await sharp(photo).metadata()

// Distance to the nearest solid pixel gives an even, round outline with soft edges
const alpha = await sharp(photo).extractChannel('alpha').raw().toBuffer()
const outline = Buffer.alloc(width * height)
const reach = STROKE + 1
const offsets = []
for (let y = -reach; y <= reach; y++) {
  for (let x = -reach; x <= reach; x++) {
    const strength = Math.min(1, Math.max(0, STROKE + 0.5 - Math.hypot(x, y)))
    if (strength > 0) offsets.push([x, y, Math.round(strength * 255)])
  }
}
for (let y = 0; y < height; y++) {
  for (let x = 0; x < width; x++) {
    if (alpha[y * width + x] < 128) continue
    for (const [dx, dy, value] of offsets) {
      const px = x + dx
      const py = y + dy
      if (px < 0 || py < 0 || px >= width || py >= height) continue
      const i = py * width + px
      if (value > outline[i]) outline[i] = value
    }
  }
}

// Fill small gaps the outline closes off (under the arms), so no specks are left inside them
const outside = new Uint8Array(width * height)
const queue = [0]
outside[0] = 1
while (queue.length) {
  const i = queue.pop()
  const x = i % width
  for (const next of [x > 0 && i - 1, x < width - 1 && i + 1, i - width, i + width]) {
    if (next === false || next < 0 || next >= outside.length || outside[next] || outline[next] === 255) continue
    outside[next] = 1
    queue.push(next)
  }
}
for (let i = 0; i < outline.length; i++) if (!outside[i]) outline[i] = 255

const raw = { raw: { width, height, channels: 1 } }
const ring = await sharp(outline, raw).blur(1.6).linear(2, -128).extractChannel(0).raw().toBuffer()
const shadow = await sharp(ring, raw).blur(5).linear(0.32, 0).extractChannel(0).raw().toBuffer()
const layer = (background, mask) =>
  sharp({ create: { width, height, channels: 3, background } }).joinChannel(mask, raw).png().toBuffer()

await sharp(await layer('#1f1e1d', shadow))
  .composite([{ input: await layer('#ffffff', ring) }, { input: photo }])
  .webp({ quality: 82, alphaQuality: 90, effort: 6 })
  .toFile(OUTPUT)

console.log(`${OUTPUT}: ${width}x${height}`)
