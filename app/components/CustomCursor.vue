<script setup lang="ts">
// Extra cursor layer for mouse users. The default cursor stays visible.
const ring = ref<HTMLElement | null>(null)
const dot = ref<HTMLElement | null>(null)
const enabled = ref(false)
const visible = ref(false)
const big = ref(false)

const HOVER_TARGETS = 'a, button, input, select, textarea, label, .card'
const LERP = 0.18

let frame = 0
const target = { x: 0, y: 0 }
const pos = { x: 0, y: 0 }

function onMove(e: PointerEvent) {
  if (e.pointerType !== 'mouse') return
  target.x = e.clientX
  target.y = e.clientY
  if (!visible.value) {
    pos.x = target.x
    pos.y = target.y
    visible.value = true
  }
  if (dot.value) dot.value.style.transform = `translate3d(${target.x}px, ${target.y}px, 0)`
}

function onOver(e: PointerEvent) {
  big.value = !!(e.target as Element | null)?.closest?.(HOVER_TARGETS)
}

function onLeave() {
  visible.value = false
}

function tick() {
  const k = prefersReducedMotion() ? 1 : LERP
  pos.x += (target.x - pos.x) * k
  pos.y += (target.y - pos.y) * k
  if (ring.value) ring.value.style.transform = `translate3d(${pos.x}px, ${pos.y}px, 0)`
  frame = requestAnimationFrame(tick)
}

onMounted(() => {
  if (!hasFinePointer()) return
  enabled.value = true
  window.addEventListener('pointermove', onMove, { passive: true })
  document.addEventListener('pointerover', onOver, { passive: true })
  document.documentElement.addEventListener('pointerleave', onLeave)
  frame = requestAnimationFrame(tick)
})

onBeforeUnmount(() => {
  cancelAnimationFrame(frame)
  window.removeEventListener('pointermove', onMove)
  document.removeEventListener('pointerover', onOver)
  document.documentElement.removeEventListener('pointerleave', onLeave)
})
</script>

<template>
  <div v-if="enabled" class="cursor" :class="{ 'is-visible': visible, 'is-big': big }" aria-hidden="true">
    <div ref="ring" class="cursor__ring"><span /></div>
    <div ref="dot" class="cursor__dot"><span /></div>
  </div>
</template>

<style scoped>
.cursor {
  position: fixed;
  inset: 0;
  z-index: 100;
  pointer-events: none;
  mix-blend-mode: difference;
  opacity: 0;
  transition: opacity 0.2s;
}

.cursor.is-visible {
  opacity: 1;
}

.cursor__ring,
.cursor__dot {
  position: absolute;
  top: 0;
  left: 0;
  will-change: transform;
}

/* Inner span is centred on the pointer and handles the size change */
.cursor__ring span,
.cursor__dot span {
  position: absolute;
  display: block;
  border-radius: 50%;
  transform: translate(-50%, -50%);
}

.cursor__ring span {
  width: 38px;
  height: 38px;
  border: 1.5px solid #fff;
  transition: width 0.25s ease, height 0.25s ease;
}

.cursor.is-big .cursor__ring span {
  width: 76px;
  height: 76px;
}

.cursor__dot span {
  width: 6px;
  height: 6px;
  background: var(--accent);
}
</style>
