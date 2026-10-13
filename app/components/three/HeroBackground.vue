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
        <NuxtImg src="/images/face-still.webp" alt="" width="512" height="512" decoding="async" />
      </div>
      <LazyHeroScene v-else-if="mode === 'scene'" />
    </Teleport>
  </ClientOnly>
</template>

<style scoped>
.hero-still {
  position: absolute;
  top: 0;
  right: 0;
  z-index: 0;
  width: min(56vw, 640px);
  aspect-ratio: 1;
  pointer-events: none;
  opacity: 0.7;
  -webkit-mask-image: radial-gradient(circle at 50% 45%, #000 35%, transparent 70%);
  mask-image: radial-gradient(circle at 50% 45%, #000 35%, transparent 70%);
}

.hero-still img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

@media (max-width: 819px) {
  .hero-still {
    left: 50%;
    width: min(100vw, 480px);
    transform: translateX(-50%);
    opacity: 0.35;
  }
}
</style>
