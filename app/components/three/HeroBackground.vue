<script setup lang="ts">
// Loads the 3D scene after the page has painted, or a still image when 3D is not wanted.
const mode = ref<'none' | 'still' | 'scene'>('none')

onMounted(() => {
  if (prefersReducedMotion() || !hasWebGL()) {
    mode.value = 'still'
    return
  }
  // Wait for the page to finish loading, then for an idle moment, so the 3D never competes with first paint
  const start = () => (mode.value = 'scene')
  const whenIdle = () => {
    if ('requestIdleCallback' in window) window.requestIdleCallback(start, { timeout: 3000 })
    else setTimeout(start, 1000)
  }
  if (document.readyState === 'complete') whenIdle()
  else window.addEventListener('load', whenIdle, { once: true })
})
</script>

<template>
  <ClientOnly>
    <Teleport to="body">
      <div v-if="mode === 'still'" class="hero-still" aria-hidden="true">
        <NuxtImg src="/images/face-still.webp" alt="" width="1024" height="1024" decoding="async" />
      </div>
      <LazyHeroScene v-else-if="mode === 'scene'" />
    </Teleport>
  </ClientOnly>
</template>

<style scoped>
.hero-still {
  position: absolute;
  top: calc(var(--nav-h) - 16px);
  right: max(0px, calc((100vw - var(--max)) / 2 - 80px));
  z-index: 0;
  width: min(60vw, 820px);
  pointer-events: none;
  opacity: 0.9;
}

.hero-still img {
  width: 100%;
  height: auto;
}

@media (max-width: 819px) {
  .hero-still {
    right: 50%;
    width: min(110vw, 560px);
    transform: translateX(50%);
    opacity: 0.35;
  }
}
</style>
