<script setup lang="ts">
// Grey candles (or a grey line, for RSI) while the chart loads. Always the same shape: it isn't real data.
defineProps<{ kind: 'candles' | 'line' }>()

const COUNT = 44
const round = (n: number) => Math.round(n * 10) / 10
// A calm wave, in % of the height
const wave = (i: number) => 50 + 17 * Math.sin(i / 5.5) + 8 * Math.sin(i / 2.1 + 1)

const candles = Array.from({ length: COUNT }, (_, i) => {
  const top = Math.min(wave(i), wave(i + 1))
  const height = Math.max(2, Math.abs(wave(i) - wave(i + 1)))
  const wick = 2 + ((i * 7) % 5)
  const x = (i * 100) / COUNT
  return { x: round(x + 0.4), middle: round(x + 1.1), top: round(top), height: round(height), from: round(top - wick), to: round(top + height + wick) }
})
const line = Array.from({ length: COUNT + 1 }, (_, i) => `${round((i * 100) / COUNT)},${round(wave(i * 1.4))}`).join(' ')
</script>

<template>
  <svg class="skeleton" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
    <template v-if="kind === 'candles'">
      <g v-for="c in candles" :key="c.x">
        <path :d="`M${c.middle} ${c.from}V${c.to}`" />
        <rect :x="c.x" :y="c.top" width="1.4" :height="c.height" />
      </g>
    </template>
    <polyline v-else :points="line" />
  </svg>
</template>

<style scoped>
/* Leaves room for the price scale on the right */
.skeleton {
  position: absolute;
  inset: 0 68px 0 0;
  z-index: 4;
  width: calc(100% - 68px);
  height: 100%;
  pointer-events: none;
  animation: pulse 1.4s ease-in-out infinite alternate;
}

rect {
  fill: var(--line);
}

path,
polyline {
  fill: none;
  stroke: var(--line);
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}

polyline {
  stroke-width: 2;
}

@keyframes pulse {
  from {
    opacity: 0.45;
  }

  to {
    opacity: 0.9;
  }
}

@media (prefers-reduced-motion: reduce) {
  .skeleton {
    animation: none;
    opacity: 0.7;
  }
}
</style>
