<script setup lang="ts">
// Shown while the API finds the subject: the photo, dimmed, with a light band sweeping over it.
import { removeBgText as text } from '~/data/tools/removeBg'

defineProps<{ imageUrl: string }>()
</script>

<template>
  <!-- Same fitted frame as the result, so the scan only sweeps over the photo -->
  <div class="stage" role="status" aria-live="polite">
    <div class="frame">
      <img :src="imageUrl" alt="" class="preview" />
      <div class="scan" aria-hidden="true" />
    </div>
    <div class="panel">
      <p class="label">{{ text.working }}</p>
    </div>
  </div>
</template>

<style scoped>
.stage {
  position: relative;
  display: grid;
  place-items: center;
  padding: clamp(12px, 2vw, 24px);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}

/* Shrink-wraps the photo, like the compare frame in the result */
.frame {
  position: relative;
  max-width: 100%;
  overflow: hidden;
  border-radius: 12px;
  box-shadow: 0 12px 40px var(--shadow);
}

.preview {
  display: block;
  width: auto;
  height: auto;
  max-width: 100%;
  max-height: min(70vh, 640px);
  opacity: 0.35;
  filter: grayscale(0.4);
}

.scan {
  position: absolute;
  inset: 0;
  background: linear-gradient(to bottom, transparent, color-mix(in srgb, var(--accent) 35%, transparent), transparent);
  background-size: 100% 30%;
  background-repeat: no-repeat;
  animation: scan 1.6s ease-in-out infinite;
}

@keyframes scan {
  from {
    background-position: 0 -30%;
  }
  to {
    background-position: 0 130%;
  }
}

.panel {
  position: absolute;
  display: grid;
  justify-items: center;
  gap: 10px;
  padding: 18px 24px;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--glass);
  backdrop-filter: blur(10px);
}

.label {
  font-weight: 600;
}

@media (prefers-reduced-motion: reduce) {
  .scan {
    animation: none;
  }
}
</style>
