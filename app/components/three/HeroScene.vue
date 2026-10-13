<script setup lang="ts">
import type { PointerState } from './FaceParticles.vue'

// Tweak the portrait here: sampling step (density), point size and placement
// height: portrait height in world units (the screen is about 4.8 units tall)
const DESKTOP = { step: 3, size: 26, height: 4.4, position: [2.1, -0.05, 0] as [number, number, number], scale: 1, stars: 1200, opacity: 1 }
const MOBILE = { step: 5, size: 26, height: 4.4, position: [0.4, 0, 0] as [number, number, number], scale: 0.85, stars: 700, opacity: 0.5 }
const AFTER_HERO_OPACITY = 0.35

const isMobile = ref(false)
const ready = ref(false)
const scroll = ref(0)
const pointer = reactive<PointerState>({ x: 0, y: 0, active: false })

const config = computed(() => (isMobile.value ? MOBILE : DESKTOP))
const opacity = computed(() => {
  if (!ready.value) return 0
  const base = config.value.opacity
  return base + (AFTER_HERO_OPACITY - base) * scroll.value
})

let mq: MediaQueryList | null = null

function onMedia() {
  isMobile.value = !!mq?.matches
}

function onPointerMove(e: PointerEvent) {
  pointer.x = (e.clientX / window.innerWidth) * 2 - 1
  pointer.y = -((e.clientY / window.innerHeight) * 2 - 1)
  pointer.active = true
}

function onPointerOut() {
  pointer.active = false
}

// Touch has no hover, so release the repel when the finger lifts
function onPointerUp(e: PointerEvent) {
  if (e.pointerType !== 'mouse') onPointerOut()
}

function onScroll() {
  scroll.value = Math.min(1, Math.max(0, window.scrollY / window.innerHeight))
}

onMounted(() => {
  mq = window.matchMedia('(max-width: 819px)')
  onMedia()
  onScroll()
  mq.addEventListener('change', onMedia)
  window.addEventListener('pointermove', onPointerMove, { passive: true })
  window.addEventListener('pointerup', onPointerUp, { passive: true })
  document.documentElement.addEventListener('pointerleave', onPointerOut)
  window.addEventListener('scroll', onScroll, { passive: true })
})

onBeforeUnmount(() => {
  mq?.removeEventListener('change', onMedia)
  window.removeEventListener('pointermove', onPointerMove)
  window.removeEventListener('pointerup', onPointerUp)
  document.documentElement.removeEventListener('pointerleave', onPointerOut)
  window.removeEventListener('scroll', onScroll)
})
</script>

<template>
  <div class="hero-scene" :style="{ opacity }" aria-hidden="true">
    <TresCanvas :alpha="true" :clear-alpha="0" :dpr="[1, 2]" power-preference="high-performance">
      <TresPerspectiveCamera :position="[0, 0, 7]" :fov="38" />
      <StarField :count="config.stars" />
      <FaceParticles
        src="/images/face.png"
        :step="config.step"
        :size="config.size"
        :height="config.height"
        :position="config.position"
        :scale="config.scale"
        :pointer="pointer"
        :scroll="scroll"
        @ready="ready = true"
      />
      <LoopVisibility />
    </TresCanvas>
  </div>
</template>

<style scoped>
.hero-scene {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  transition: opacity 0.6s ease;
}

.hero-scene :deep(*) {
  pointer-events: none !important;
}
</style>
