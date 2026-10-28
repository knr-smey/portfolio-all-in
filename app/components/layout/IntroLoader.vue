<script setup lang="ts">
// Opening intro: flowing particle "mountains" with the site name.
// An inline head script marks <html> as `intro-playing` or `intro-seen` before first paint,
// so returning visitors never see the intro overlay.
import { site } from '~/data/site'

const MIN_DURATION = 500 // ms the intro stays up at minimum (fast and responsive)
const MAX_DURATION = 1400 // never block the site longer than this
const LEAVE_DURATION = 350 // smooth, fast exit

const visible = ref(true)
const leaving = ref(false)
const progress = ref(0)
const canvas = ref<HTMLCanvasElement | null>(null)
const letters = site.intro.name.split('')

useHead({
  script: [
    {
      key: 'intro-state',
      tagPosition: 'head',
      innerHTML:
        "try{var h=document.documentElement;var seen=localStorage.getItem('intro-seen')||sessionStorage.getItem('intro-seen');h.classList.add(seen?'intro-seen':'intro-playing')}catch(e){}",
    },
  ],
})

let frame = 0
let stopParticles: (() => void) | undefined

/** Height of the particle landscape at (x, z) and time t: lightweight waves plus two peaks. */
function terrain(x: number, z: number, t: number) {
  return (
    Math.sin(x * 0.55 + t * 0.5) * 0.45 +
    Math.sin(z * 0.9 - t * 0.35) * 0.35 +
    Math.sin((x + z) * 0.45 + t * 0.25) * 0.5 +
    Math.sin(x * 1.7 - z * 1.3 + t * 0.8) * 0.12 +
    2.6 * Math.exp(-((x + 2.4) ** 2) / 2.5 - ((z - 6.5) ** 2) / 5) +
    2.0 * Math.exp(-((x - 3.4) ** 2) / 3.5 - ((z - 7.5) ** 2) / 5)
  )
}

function startParticles(el: HTMLCanvasElement, animate: boolean) {
  const ctx = el.getContext('2d')
  if (!ctx) return
  const small = window.innerWidth < 820
  // Optimized grid dimensions to eliminate CPU lag while maintaining visual density
  const cols = small ? 40 : 65
  const rows = small ? 40 : 55
  const jitter = Array.from({ length: cols * rows }, () => [Math.random() - 0.5, Math.random() - 0.5] as const)

  const resize = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5)
    el.width = el.clientWidth * dpr
    el.height = el.clientHeight * dpr
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  }
  resize()
  window.addEventListener('resize', resize)

  const draw = (now: number) => {
    const t = now / 1000
    const w = el.clientWidth
    const h = el.clientHeight
    const focal = Math.max(w * 0.62, h * 0.75)
    const horizon = h * 0.3
    const camY = 3.2
    ctx.clearRect(0, 0, w, h)
    ctx.fillStyle = '#8fe3ff'

    for (let r = 0; r < rows; r++) {
      const zBase = 1.5 + Math.pow(r / rows, 1.35) * 13
      const halfWidth = ((w / 2) * zBase) / focal + 0.3
      for (let c = 0; c < cols; c++) {
        const [jx, jz] = jitter[r * cols + c]!
        const x = -halfWidth + ((c + 0.5 + jx) / cols) * halfWidth * 2
        const z = zBase + jz * 0.15
        const y = terrain(x, z, t)
        const sx = w / 2 + (x / z) * focal
        const sy = horizon + ((camY - y) / z) * focal * 0.85
        if (sx < -4 || sx > w + 4 || sy < -4 || sy > h + 4) continue
        const ridge = Math.min(1, Math.max(0, (y + 0.4) / 3))
        const depth = 1 - (z - 1.5) / 15
        ctx.globalAlpha = Math.min(1, (0.14 + ridge * 1.1) * (0.45 + depth * 0.55))
        const size = Math.max(1, 2.6 / Math.sqrt(z))
        ctx.fillRect(sx, sy, size, size)
      }
    }
    ctx.globalAlpha = 1
    if (animate) frame = requestAnimationFrame(draw)
  }

  if (animate) frame = requestAnimationFrame(draw)
  else draw(4000)

  return () => {
    cancelAnimationFrame(frame)
    window.removeEventListener('resize', resize)
  }
}

function dismissIntro() {
  if (leaving.value || !visible.value) return
  progress.value = 100
  leaving.value = true
  const html = document.documentElement
  html.classList.remove('intro-playing')
  window.dispatchEvent(new Event('intro:done'))
  setTimeout(() => {
    visible.value = false
    html.style.overflow = ''
    stopParticles?.()
  }, LEAVE_DURATION)
}

function onKey(e: KeyboardEvent) {
  if (e.key === 'Escape' || e.key === ' ' || e.key === 'Enter') {
    dismissIntro()
  }
}

onMounted(() => {
  const html = document.documentElement
  if (!html.classList.contains('intro-playing')) {
    visible.value = false
    return
  }
  try {
    sessionStorage.setItem('intro-seen', '1')
    localStorage.setItem('intro-seen', '1')
  } catch {
    // Storage blocked
  }

  const reduced = prefersReducedMotion()
  html.style.overflow = 'hidden'
  stopParticles = canvas.value ? startParticles(canvas.value, !reduced) : undefined

  window.addEventListener('keydown', onKey)

  const start = performance.now()
  const minTime = reduced ? 300 : MIN_DURATION
  const tick = () => {
    if (leaving.value) return
    progress.value = Math.min(100, Math.round(((performance.now() - start) / minTime) * 100))
    if (progress.value < 100) requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)

  const loaded = new Promise<void>((resolve) => {
    if (document.readyState === 'complete' || document.readyState === 'interactive') resolve()
    else window.addEventListener('DOMContentLoaded', () => resolve(), { once: true })
  })
  const minWait = new Promise((resolve) => setTimeout(resolve, minTime))
  const maxWait = new Promise((resolve) => setTimeout(resolve, MAX_DURATION))

  Promise.race([Promise.all([loaded, minWait]), maxWait]).then(() => {
    dismissIntro()
  })
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKey)
  stopParticles?.()
})
</script>

<template>
  <div v-if="visible" class="intro" :class="{ 'is-leaving': leaving }" aria-hidden="true" @click="dismissIntro">
    <canvas ref="canvas" class="intro__canvas" />
    <button class="intro__skip" type="button" aria-label="Skip intro" @click.stop="dismissIntro">
      Skip ✕
    </button>
    <div class="intro__center">
      <p class="intro__name">
        <span v-for="(letter, i) in letters" :key="i" class="intro__letter" :style="{ '--i': i }">{{
          letter === ' ' ? ' ' : letter
        }}</span>
      </p>
      <p class="intro__tagline">{{ site.intro.tagline }}</p>
    </div>
    <div class="intro__bottom">
      <span class="intro__progress-text">{{ site.intro.loading }} · {{ progress }}%</span>
      <span class="intro__bar"><span :style="{ transform: `scaleX(${progress / 100})` }" /></span>
    </div>
  </div>
</template>

<style scoped>
.intro {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: grid;
  place-items: center;
  background: #05060b;
  cursor: pointer;
  transition: opacity 0.35s ease, visibility 0.35s;
  animation: intro-failsafe 0s linear 2s forwards;
}

.intro.is-leaving {
  opacity: 0;
  visibility: hidden;
}

.intro__skip {
  position: absolute;
  top: calc(20px + env(safe-area-inset-top));
  right: calc(20px + env(safe-area-inset-right));
  z-index: 10;
  padding: 6px 14px;
  border-radius: 999px;
  border: 1px solid rgb(255 255 255 / 0.15);
  background: rgb(12 14 24 / 0.6);
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.75rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  cursor: pointer;
  backdrop-filter: blur(8px);
  transition: all 0.2s ease;
}

.intro__skip:hover {
  color: #fff;
  border-color: var(--accent);
  background: rgb(12 14 24 / 0.9);
}

.intro__canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.intro__center {
  position: relative;
  display: grid;
  justify-items: center;
  gap: 12px;
  padding-inline: 24px;
  text-align: center;
  transition: transform 0.35s cubic-bezier(0.7, 0, 0.3, 1), filter 0.35s;
}

.is-leaving .intro__center {
  transform: scale(1.04);
  filter: blur(4px);
}

.intro__name {
  font-family: var(--font-display);
  font-size: clamp(2.4rem, 9vw, 6.5rem);
  font-weight: 800;
  line-height: 1;
  letter-spacing: -0.02em;
  color: #fff;
  text-shadow: 0 0 40px rgb(143 227 255 / 0.35);
}

.intro__letter {
  display: inline-block;
  opacity: 0;
  transform: translateY(0.3em);
  filter: blur(6px);
  animation: intro-letter 0.4s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
  animation-delay: calc(0.08s + var(--i) * 0.03s);
}

.intro__tagline {
  font-family: var(--font-mono);
  font-size: 0.85rem;
  letter-spacing: 0.3em;
  text-transform: uppercase;
  color: var(--accent);
  opacity: 0;
  animation: intro-fade 0.4s ease 0.2s forwards;
}

.intro__bottom {
  position: absolute;
  bottom: calc(32px + env(safe-area-inset-bottom));
  left: 50%;
  display: grid;
  justify-items: center;
  gap: 10px;
  width: min(240px, 60vw);
  transform: translateX(-50%);
}

.intro__progress-text {
  font-family: var(--font-mono);
  font-size: 0.75rem;
  color: var(--muted);
  font-variant-numeric: tabular-nums;
}

.intro__bar {
  width: 100%;
  height: 1px;
  background: rgb(255 255 255 / 0.12);
  overflow: hidden;
}

.intro__bar span {
  display: block;
  height: 100%;
  background: var(--accent);
  transform-origin: left;
}

@keyframes intro-letter {
  to {
    opacity: 1;
    transform: none;
    filter: none;
  }
}

@keyframes intro-fade {
  to {
    opacity: 1;
  }
}

@keyframes intro-failsafe {
  to {
    visibility: hidden;
    opacity: 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .intro__letter,
  .intro__tagline {
    animation-duration: 0.01ms;
    animation-delay: 0s;
  }
}
</style>
