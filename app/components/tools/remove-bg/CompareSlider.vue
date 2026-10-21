<script setup lang="ts">
// Before / after slider: drag anywhere on the photo to compare the original with the cut-out.
import { removeBgText as text } from '~/data/tools/removeBg'

defineProps<{
  originalUrl: string
  resultUrl: string
  matte: string // background colour behind the cut-out; empty = checkerboard (transparent)
}>()

const split = ref(50)
</script>

<template>
  <!-- The stage fills the width; the frame inside shrinks to the photo's own shape (tall, wide or square),
       so the slider line and labels always sit on the photo itself -->
  <div class="stage">
    <div class="compare" :class="{ 'is-checker': !matte }" :style="{ '--split': `${split}%`, '--matte': matte || 'transparent' }">
      <img :src="resultUrl" :alt="text.result" class="compare__img" />
      <img :src="originalUrl" :alt="text.original" class="compare__img compare__img--original" />
      <span class="compare__line" aria-hidden="true" />
      <span class="compare__tag compare__tag--left">{{ text.original }}</span>
      <span class="compare__tag compare__tag--right">{{ text.result }}</span>
      <input v-model.number="split" type="range" min="0" max="100" class="compare__range" :aria-label="text.compareLabel" />
    </div>
  </div>
</template>

<style scoped>
.stage {
  display: grid;
  place-items: center;
  padding: clamp(12px, 2vw, 24px);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}

/* Shrink-wraps the photo: the same size and shape as the image */
.compare {
  position: relative;
  max-width: 100%;
  overflow: hidden;
  border-radius: 12px;
  background: var(--matte);
  box-shadow: 0 12px 40px var(--shadow);
  user-select: none;
}

.compare.is-checker {
  background-color: #fff;
  background-image:
    linear-gradient(45deg, #e6e6ee 25%, transparent 25%),
    linear-gradient(-45deg, #e6e6ee 25%, transparent 25%),
    linear-gradient(45deg, transparent 75%, #e6e6ee 75%),
    linear-gradient(-45deg, transparent 75%, #e6e6ee 75%);
  background-size: 20px 20px;
  background-position: 0 0, 0 10px, 10px -10px, -10px 0;
}

/* Fits any photo: never taller than most of the screen, never wider than the page */
.compare__img {
  display: block;
  width: auto;
  height: auto;
  max-width: 100%;
  max-height: min(70vh, 640px);
}

/* Original sits exactly on top of the result and covers it up to the slider */
.compare__img--original {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  max-height: none;
  clip-path: inset(0 calc(100% - var(--split)) 0 0);
}

.compare__line {
  position: absolute;
  top: 0;
  bottom: 0;
  left: var(--split);
  width: 2px;
  background: var(--accent);
  box-shadow: 0 0 12px color-mix(in srgb, var(--accent) 60%, transparent);
  pointer-events: none;
}

.compare__line::after {
  content: '⇆';
  position: absolute;
  top: 50%;
  left: 50%;
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--accent);
  color: #0c0e18;
  font-size: 1rem;
  transform: translate(-50%, -50%);
}

.compare__tag {
  position: absolute;
  top: 12px;
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  background: rgb(12 14 24 / 0.7);
  color: #fff;
  font-family: var(--font-mono);
  font-size: 0.75rem;
  pointer-events: none;
}

.compare__tag--left {
  left: 12px;
}

.compare__tag--right {
  right: 12px;
}

/* Invisible slider stretched over the image: drag anywhere to compare */
.compare__range {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  margin: 0;
  opacity: 0;
  cursor: ew-resize;
}

.compare__range:focus-visible + .compare__line,
.compare:has(.compare__range:focus-visible) {
  outline: 2px solid var(--accent);
}
</style>
