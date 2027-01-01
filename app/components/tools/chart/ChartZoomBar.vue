<script setup lang="ts">
// Zoom, move and reset buttons at the bottom of the chart. With a mouse they show on hover.
defineProps<{ autoFit: boolean }>()
defineEmits<{ zoom: [factor: number]; move: [part: number]; reset: []; fit: [] }>()
const { text } = useChartLanguage()
</script>

<template>
  <div class="zoom" role="group" :aria-label="text.zoom.label">
    <button type="button" :aria-label="text.zoom.out" :title="text.zoom.out" @click="$emit('zoom', 1.35)">
      <svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10" /></svg>
    </button>
    <button type="button" :aria-label="text.zoom.in" :title="text.zoom.in" @click="$emit('zoom', 1 / 1.35)">
      <svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10M8 3v10" /></svg>
    </button>
    <button type="button" :aria-label="text.zoom.back" :title="text.zoom.back" @click="$emit('move', -0.3)">
      <svg viewBox="0 0 16 16" aria-hidden="true"><path d="m10 3-5 5 5 5" /></svg>
    </button>
    <button type="button" :aria-label="text.zoom.forward" :title="text.zoom.forward" @click="$emit('move', 0.3)">
      <svg viewBox="0 0 16 16" aria-hidden="true"><path d="m6 3 5 5-5 5" /></svg>
    </button>
    <button type="button" :aria-label="text.zoom.reset" :title="text.zoom.reset" @click="$emit('reset')">
      <svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8a5 5 0 1 0 1.6-3.7L3 5.8M3 2.6v3.2h3.2" /></svg>
    </button>
    <button v-if="!autoFit" type="button" class="fit" :title="text.zoom.fitHint" @click="$emit('fit')">{{ text.zoom.fit }}</button>
  </div>
</template>

<style scoped>
.zoom {
  position: absolute;
  z-index: 3;
  bottom: 38px; /* above the time axis */
  left: calc(50% - 34px); /* centre of the candles, without the price axis */
  display: flex;
  gap: 4px;
  transform: translateX(-50%);
  transition: opacity 0.15s;
}

button {
  display: grid;
  place-items: center;
  min-width: 34px;
  height: 34px;
  padding: 0;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface-2);
  color: var(--muted);
}

button:hover {
  border-color: var(--muted);
  color: var(--fg);
}

.fit {
  padding-inline: 12px;
  color: var(--accent);
  font-size: 0.8rem;
  white-space: nowrap;
}

svg {
  width: 14px;
  height: 14px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

</style>
