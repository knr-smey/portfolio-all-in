<script setup lang="ts">
// Draws a few made-up candles for a lesson.
import type { Figure } from '~/data/tools/trade-learn/types'

const props = defineProps<{ figure: Figure }>()
const { text } = useTradeLearn()

const STEP = 44
const width = computed(() => props.figure.candles.length * STEP)
const y = (value: number) => 200 - value * 2
const candles = computed(() =>
  props.figure.candles.map(([open, high, low, close], i) => ({
    x: i * STEP + STEP / 2, up: close >= open, high: y(high), low: y(low),
    top: y(Math.max(open, close)), height: Math.max(2, Math.abs(close - open) * 2),
  })),
)
</script>

<template>
  <figure class="card figure">
    <div class="plot">
      <svg :viewBox="`0 0 ${width} 200`" role="img" :aria-label="figure.caption">
        <line v-for="line in figure.lines" :key="line.label" x1="0" :x2="width" :y1="y(line.at)" :y2="y(line.at)" class="level" />
        <g v-for="c in candles" :key="c.x" :class="c.up ? 'up' : 'down'">
          <line :x1="c.x" :x2="c.x" :y1="c.high" :y2="c.low" />
          <rect :x="c.x - 10" :y="c.top" width="20" :height="c.height" rx="2" />
        </g>
      </svg>
      <ul v-if="figure.lines" class="labels" aria-hidden="true">
        <li v-for="line in figure.lines" :key="line.label" :style="{ top: `${100 - line.at}%` }">{{ line.label }}</li>
      </ul>
    </div>
    <figcaption>{{ figure.caption }} <span class="muted">{{ text.lessons.sample }}</span></figcaption>
  </figure>
</template>

<style scoped>
.figure {
  display: grid;
  gap: 16px;
  margin: 0;
  padding: 20px;
}

.plot {
  display: flex;
  max-width: 460px;
}

svg {
  flex: 1;
  min-width: 0;
}

.up {
  fill: var(--success);
  stroke: var(--success);
}

.down {
  fill: var(--danger);
  stroke: var(--danger);
}

.up line,
.down line {
  stroke-width: 2;
}

.level {
  stroke: var(--muted);
  stroke-dasharray: 4 4;
}

.labels {
  position: relative;
  width: 84px;
  padding: 0;
  list-style: none;
}

.labels li {
  position: absolute;
  left: 8px;
  color: var(--muted);
  font-size: 0.8rem;
  line-height: 1;
  transform: translateY(-50%);
}

figcaption {
  font-size: 0.9rem;
}
</style>
