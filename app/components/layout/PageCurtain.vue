<script setup lang="ts">
// Covers the screen while moving between pages, so the scroll jump (to the top, or back to the
// saved position) happens out of sight. Scroll handling itself lives in app/router.options.ts.
import { site } from '~/data/site'

const COVER_MS = 450
const REVEAL_MS = 600
const FAILSAFE_MS = 4000

const state = ref<'idle' | 'covering' | 'covered' | 'revealing'>('idle')
const router = useRouter()
const nuxtApp = useNuxtApp()

let ready = false
let failsafe: ReturnType<typeof setTimeout> | undefined

function reveal() {
  clearTimeout(failsafe)
  if (state.value === 'idle' || state.value === 'revealing') return
  state.value = 'revealing'
  setTimeout(() => (state.value = 'idle'), REVEAL_MS)
}

const removeGuard = router.beforeEach((to, from) => {
  // Not on first load, not for same-page links (/#about), and not for reduced motion
  if (!ready || to.path === from.path || prefersReducedMotion()) return
  state.value = 'covering'
  failsafe = setTimeout(reveal, FAILSAFE_MS)
  return new Promise<void>((resolve) =>
    setTimeout(() => {
      state.value = 'covered'
      resolve()
    }, COVER_MS),
  )
})

// Navigation cancelled or failed: don't leave the curtain down
const removeAfter = router.afterEach((_to, _from, failure) => {
  if (failure) reveal()
})

// New page has rendered (and scroll has been restored): lift the curtain
const removeHook = nuxtApp.hook('page:finish', () => {
  if (state.value === 'covered') setTimeout(reveal, 120)
})

onMounted(() => (ready = true))
onBeforeUnmount(() => {
  removeGuard()
  removeAfter()
  removeHook()
  clearTimeout(failsafe)
})
</script>

<template>
  <div v-if="state !== 'idle'" class="curtain" :class="`is-${state}`" aria-hidden="true">
    <div class="curtain__panel">
      <p class="curtain__name">{{ site.intro.name }}</p>
      <p class="curtain__loading">{{ site.intro.loading }}<span>.</span><span>.</span><span>.</span></p>
    </div>
  </div>
</template>

<style scoped>
.curtain {
  position: fixed;
  inset: 0;
  z-index: 900;
  pointer-events: all;
}

.curtain__panel {
  position: absolute;
  inset: 0;
  display: grid;
  place-content: center;
  justify-items: center;
  gap: 12px;
  border-radius: 28px 28px 0 0;
  background: #0b0d16;
  box-shadow: 0 -30px 80px rgb(0 0 0 / 0.5);
  transform: translateY(100%);
  transition: transform 0.45s cubic-bezier(0.7, 0, 0.3, 1), border-radius 0.45s;
}

/* Slide up from the bottom to cover… */
.is-covering .curtain__panel,
.is-covered .curtain__panel {
  transform: translateY(0);
  border-radius: 0;
}

/* …then keep going up and out of view */
.is-revealing .curtain__panel {
  transform: translateY(-100%);
  border-radius: 0 0 28px 28px;
  transition-duration: 0.6s;
}

.curtain__name {
  font-family: var(--font-display);
  font-size: clamp(2.4rem, 9vw, 6rem);
  font-weight: 800;
  letter-spacing: -0.02em;
  color: #3a3f5c;
}

.curtain__loading {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--muted);
}

.curtain__loading span {
  animation: blink 1s infinite;
}

.curtain__loading span:nth-child(2) {
  animation-delay: 0.2s;
}

.curtain__loading span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes blink {
  50% {
    opacity: 0;
  }
}
</style>
