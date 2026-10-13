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
        <NuxtImg src="/images/face-still.webp" alt="" width="334" height="902" decoding="async" />
      </div>
      <LazyHeroScene v-else-if="mode === 'scene'" />
    </Teleport>
  </ClientOnly>
</template>

<style scoped>
.hero-still {
  position: absolute;
  top: calc(var(--nav-h) + 8px);
  right: max(4vw, calc((100vw - var(--max)) / 2));
  z-index: 0;
  height: min(88vh, 860px);
  pointer-events: none;
  opacity: 0.75;
  -webkit-mask-image: linear-gradient(to bottom, #000 80%, transparent);
  mask-image: linear-gradient(to bottom, #000 80%, transparent);
}

.hero-still img {
  width: auto;
  height: 100%;
}

@media (max-width: 819px) {
  .hero-still {
    right: 50%;
    transform: translateX(50%);
    opacity: 0.3;
  }
}
</style>
