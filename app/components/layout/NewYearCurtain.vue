<script setup lang="ts">
import type { Curtain } from '~/lib/curtain3d'
import { curtainSeenKey as STORAGE_KEY, newYear as t } from '~/data/newYear'

const target = new Date(t.year, 0, 1)

// Shared with the nav button, which can bring the curtain back down
const { visible } = useNewYearCurtain()
const { theme } = useTheme()
const opening = ref(false)
const swinging = ref(false)
const glReady = ref(false)
// No WebGL on this device: show the CSS pleats instead of the plain velvet placeholder
const noGl = ref(false)
const root = ref<HTMLElement | null>(null)
const glHost = ref<HTMLElement | null>(null)
const enterButton = ref<HTMLButtonElement | null>(null)
const { parts, finished } = useNewYearCountdown(target)

const units = (Object.keys(t.units) as (keyof typeof t.units)[]).map(key => ({ key, label: t.units[key] }))
const pad = (n: number) => String(n).padStart(2, '0')

let curtain: Curtain | null = null
let glRun = 0
let autoOpen: ReturnType<typeof setTimeout> | undefined
let closeTimer: ReturnType<typeof setTimeout> | undefined
let returnFocus: HTMLElement | null = null

const reducedMotion = () => matchMedia('(prefers-reduced-motion: reduce)').matches

// Start downloading the 3D curtain straight away, while the page is still starting up
let curtainModule: Promise<typeof import('~/lib/curtain3d')> | null = null
const loadCurtain = () => (curtainModule ??= import('~/lib/curtain3d'))
if (import.meta.client && visible.value && document.documentElement.dataset.curtain !== 'seen') loadCurtain().catch(() => {})

function lockScroll(on: boolean) {
  document.documentElement.style.overflow = on ? 'hidden' : ''
}

// The 3D velvet curtain. Until it loads, or without WebGL, a CSS velvet curtain in the same colour shows.
async function startGl(startOpen: number) {
  const run = ++glRun
  if (!hasWebGl()) {
    noGl.value = true
    return
  }
  try {
    const { createCurtain } = await loadCurtain()
    if (run !== glRun || !visible.value || opening.value || !root.value || !glHost.value) return
    const css = getComputedStyle(document.documentElement)
    curtain = createCurtain(root.value, glHost.value, {
      color: css.getPropertyValue('--curtain').trim(),
      trim: css.getPropertyValue('--accent').trim(),
      light: theme.value === 'light',
      startOpen: reducedMotion() ? 0 : startOpen,
      still: reducedMotion(),
      onOpenRequest: open,
      onOpened: finish,
      onReady: () => (glReady.value = true),
    })
    curtain.setTarget(0)
  } catch {
    // No WebGL after all: keep the CSS curtain
    noGl.value = true
  }
}

function hasWebGl() {
  try {
    const probe = document.createElement('canvas')
    return !!(probe.getContext('webgl2') || probe.getContext('webgl'))
  } catch {
    return false
  }
}

function stopGl() {
  glRun++
  curtain?.dispose()
  curtain = null
  glReady.value = false
}

function open() {
  if (opening.value) return
  opening.value = true
  clearTimeout(autoOpen)
  try {
    sessionStorage.setItem(STORAGE_KEY, '1')
  } catch {}
  // With reduced motion the curtain fades away instead of drawing back
  if (curtain && !reducedMotion()) {
    curtain.setTarget(1)
    closeTimer = setTimeout(finish, 3000) // in case the opening never reports back
  } else {
    closeTimer = setTimeout(finish, reducedMotion() ? 400 : 1500)
  }
}

function finish() {
  if (!visible.value) return
  clearTimeout(closeTimer)
  stopGl()
  visible.value = false
  lockScroll(false)
  returnFocus?.focus({ preventScroll: true })
  returnFocus = null
}

// Each time the curtain comes down: stop the page scrolling, focus the button, load the 3D curtain
function shown(startOpen: number) {
  opening.value = false
  swinging.value = startOpen > 0 && !reducedMotion()
  lockScroll(true)
  // After midnight there is nothing to count: greet, then open by itself
  if (finished.value) autoOpen = setTimeout(open, 3500)
  nextTick(() => {
    enterButton.value?.focus({ preventScroll: true, focusVisible: false } as FocusOptions)
    startGl(startOpen)
  })
}

onMounted(() => {
  let seen = false
  try {
    seen = sessionStorage.getItem(STORAGE_KEY) === '1'
  } catch {}
  if (seen || Date.now() >= NEW_YEAR_SHOW_UNTIL) visible.value = false
  if (visible.value) shown(0)
  // It's really gone now, so the nav button can bring it back
  nextTick(() => delete document.documentElement.dataset.curtain)
})

// Brought back by the nav button: the curtain swings shut
watch(visible, (on) => {
  if (!on) return
  returnFocus = document.activeElement as HTMLElement | null
  shown(1)
})

// The countdown reaching zero while the curtain is down
watch(finished, (done) => {
  if (done && visible.value && !opening.value) autoOpen = setTimeout(open, 3500)
})

onBeforeUnmount(() => {
  clearTimeout(autoOpen)
  clearTimeout(closeTimer)
  stopGl()
  lockScroll(false)
})
</script>

<template>
  <div
    v-if="visible"
    ref="root"
    class="curtain"
    :class="{ open: opening, gl: glReady, pleats: noGl, swing: swinging, still: glReady && reducedMotion() }"
    role="dialog"
    aria-modal="true"
    :aria-label="t.label"
    @keydown.esc="open"
    @keydown.tab.prevent
  >
    <div class="panel left" aria-hidden="true" />
    <div class="panel right" aria-hidden="true" />
    <div ref="glHost" class="gl-host" aria-hidden="true" />

    <div class="stage">
      <p class="eyebrow">{{ finished ? t.done : t.eyebrow }}</p>
      <p class="year">{{ t.year }}</p>

      <div v-if="!finished" class="clock" role="timer" aria-live="off">
        <div v-for="unit in units" :key="unit.key" class="unit">
          <span class="num">{{ parts ? pad(parts[unit.key]) : '--' }}</span>
          <span class="label">{{ unit.label }}</span>
        </div>
      </div>
      <p v-else class="note">{{ t.doneNote }}</p>

      <button ref="enterButton" class="enter" type="button" @click="open">{{ t.enter }}</button>
      <p v-if="glReady" class="hint">{{ t.hint }}</p>
    </div>
  </div>
</template>

<style scoped>
.curtain {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: grid;
  place-items: center;
  padding: var(--gutter);
  overflow: hidden;
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
}

/* Already opened in this tab (curtainInitScript in data/newYear.ts) */
:root[data-curtain='seen'] .curtain {
  display: none;
}

/* While it opens, the page behind can already be used */
.curtain.open {
  pointer-events: none;
}

.gl-host {
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 0.3s;
}

/* Once the 3D curtain has drawn it fades in over the CSS one, which then steps aside */
.gl .gl-host {
  opacity: 1;
}

.gl .panel,
.gl.curtain::before {
  opacity: 0;
}

/* Reduced motion: the whole curtain fades out instead of drawing back */
.still {
  transition: opacity 0.4s;
}

.still.open {
  opacity: 0;
}

/* Brought back from the nav: the CSS panels slide shut too */
.swing .left {
  animation: swing-left 1.2s cubic-bezier(0.7, 0, 0.2, 1);
}

.swing .right {
  animation: swing-right 1.2s cubic-bezier(0.7, 0, 0.2, 1);
}

@keyframes swing-left {
  from {
    transform: translateX(-101%);
  }
}

@keyframes swing-right {
  from {
    transform: translateX(101%);
  }
}

/* Two halves of a pleated curtain; each pleat goes light, dark, light */
.panel {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 50.5%;
  /* Plain velvet while the 3D curtain loads, so the swap is a fade and not a different curtain */
  background:
    linear-gradient(to bottom, transparent 80%, color-mix(in srgb, var(--curtain) 70%, black)),
    linear-gradient(
      90deg,
      color-mix(in srgb, var(--curtain) 60%, black),
      var(--curtain) 25%,
      var(--curtain) 80%,
      color-mix(in srgb, var(--curtain) 70%, black)
    );
  transition:
    transform 1.4s cubic-bezier(0.7, 0, 0.2, 1),
    opacity 0.3s 0.3s;
}

/* Without WebGL the CSS curtain is all there is, so it gets pleats */
.pleats .panel {
  background:
    linear-gradient(to bottom, transparent 80%, color-mix(in srgb, var(--curtain) 70%, black)),
    repeating-linear-gradient(
      90deg,
      var(--curtain) 0,
      color-mix(in srgb, var(--curtain) 55%, black) 24px,
      color-mix(in srgb, var(--curtain) 80%, white) 42px,
      var(--curtain) 52px
    );
}

.left {
  left: 0;
  box-shadow: inset -14px 0 18px -12px var(--shadow);
}

.right {
  right: 0;
  box-shadow: inset 14px 0 18px -12px var(--shadow);
}

/* A thin accent rail along the top */
.curtain::before {
  content: '';
  position: absolute;
  inset: 0 0 auto;
  height: 3px;
  background: var(--accent);
  z-index: 1;
  transition: opacity 0.6s;
}

.open .left {
  transform: translateX(-101%);
}

.open .right {
  transform: translateX(101%);
}

.open::before {
  opacity: 0;
}

/* A programme card hung on the curtain, readable on the velvet in both themes */
.stage {
  position: relative;
  max-width: 560px;
  padding: 28px clamp(16px, 5vw, 36px);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: color-mix(in srgb, var(--bg) 88%, transparent);
  backdrop-filter: blur(8px);
  box-shadow: 0 24px 60px -24px var(--shadow);
  text-align: center;
  transition:
    opacity 0.4s,
    transform 0.4s;
}

.open .stage {
  opacity: 0;
  transform: scale(0.97);
}

.eyebrow {
  margin: 0;
  font-family: var(--font-mono);
  font-size: 0.8rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--warm);
}

.year {
  margin: 8px 0 28px;
  font-family: var(--font-display);
  font-size: clamp(3rem, 15vw, 6rem);
  font-weight: 700;
  line-height: 1;
  color: var(--fg);
}

.clock {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
}

.unit {
  display: grid;
  gap: 6px;
  padding: 14px 6px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  background: color-mix(in srgb, var(--bg) 80%, transparent);
}

.num {
  font-family: var(--font-display);
  font-size: clamp(1.5rem, 8vw, 2.5rem);
  font-variant-numeric: tabular-nums;
  color: var(--accent);
}

.label {
  font-family: var(--font-mono);
  font-size: 0.68rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted);
}

.note {
  margin: 0;
  color: var(--muted);
  font-size: 1.05rem;
}

.enter {
  margin-top: 28px;
  padding: 14px 28px;
  border: 0;
  border-radius: var(--radius-pill);
  background: var(--accent);
  color: var(--bg);
  font: 600 1rem var(--font-body);
  cursor: var(--cursor-mac-pointer);
  transition: background 0.2s;
}

.enter:hover {
  background: var(--accent-hover);
}

.enter:focus-visible {
  outline: 2px solid var(--fg);
  outline-offset: 3px;
}

.hint {
  margin: 14px 0 0;
  font-family: var(--font-mono);
  font-size: 0.7rem;
  letter-spacing: 0.06em;
  color: var(--muted);
}

/* No sliding for people who turn motion off: the curtain just fades */
@media (prefers-reduced-motion: reduce) {
  .panel,
  .stage {
    transition: opacity 0.4s;
    animation: none;
  }

  .open .left,
  .open .right {
    transform: none;
  }

  .open .panel,
  .open .stage {
    opacity: 0;
    transform: none;
  }
}
</style>