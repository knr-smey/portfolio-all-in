<script setup lang="ts">
// Strategy against buy-and-hold, one point per week. Both lines use the same scale.
import type { Backtest } from '~/types/tradeLearn'

const props = defineProps<{ curve: Backtest['curve'] }>()
const { text: all } = useTradeLearn()
const text = all.results.chart

const W = 1000
const H = 300
const percent = (value: number) => `${formatSigned(value, 0)}%`

const scale = computed(() => {
  const values = props.curve.flatMap(([, s, h]) => [s, h])
  const rough = (Math.max(0, ...values) - Math.min(0, ...values) || 1) / 4
  const size = 10 ** Math.floor(Math.log10(rough))
  const step = [1, 2, 5, 10].map((n) => n * size).find((n) => n >= rough)!
  const low = Math.min(0, ...values) // not rounded down: a loss can never be more than 100%
  const high = Math.ceil(Math.max(0, ...values) / step) * step
  const first = Math.ceil(low / step)
  const ticks = Array.from({ length: Math.round(high / step) - first + 1 }, (_, i) => (first + i) * step)
  return { ticks, y: (v: number) => ((high - v) / (high - low)) * H }
})
const x = (i: number) => (i / Math.max(1, props.curve.length - 1)) * W
const line = (column: 1 | 2) => props.curve.map((p, i) => `${x(i).toFixed(1)},${scale.value.y(p[column]).toFixed(1)}`).join(' ')
const last = computed(() => props.curve.at(-1)!)

const hovered = ref<number | null>(null)
function move(e: PointerEvent) {
  const box = (e.currentTarget as HTMLElement).getBoundingClientRect()
  const at = Math.round(((e.clientX - box.left) / box.width) * (props.curve.length - 1))
  hovered.value = Math.min(props.curve.length - 1, Math.max(0, at))
}
const shown = computed(() => (hovered.value == null ? null : props.curve[hovered.value]!))
</script>

<template>
  <figure class="curve">
    <figcaption>
      <h3>{{ text.title }}</h3>
      <ul class="legend">
        <li><span class="key key--strategy" aria-hidden="true" />{{ text.strategy }} <b>{{ percent((shown ?? last)[1]) }}</b></li>
        <li><span class="key key--hold" aria-hidden="true" />{{ text.hold }} <b>{{ percent((shown ?? last)[2]) }}</b></li>
      </ul>
      <p class="muted day">{{ shown ? formatDate(shown[0]) : text.hint }}</p>
    </figcaption>
    <div class="plot">
      <div class="axis" aria-hidden="true">
        <span v-for="tick in scale.ticks" :key="tick" :style="{ top: `${(scale.y(tick) / H) * 100}%` }">{{ percent(tick) }}</span>
      </div>
      <div class="area" @pointermove="move" @pointerdown="move" @pointerleave="hovered = null">
        <svg :viewBox="`0 0 ${W} ${H}`" preserveAspectRatio="none" role="img" :aria-label="text.label(percent(last[1]), percent(last[2]))">
          <line v-for="tick in scale.ticks" :key="tick" x1="0" :x2="W" :y1="scale.y(tick)" :y2="scale.y(tick)" class="grid" :class="{ 'grid--zero': tick === 0 }" />
          <polyline :points="line(2)" class="line line--hold" />
          <polyline :points="line(1)" class="line line--strategy" />
          <line v-if="hovered != null" :x1="x(hovered)" :x2="x(hovered)" y1="0" :y2="H" class="cross" />
        </svg>
      </div>
      <p class="dates muted" aria-hidden="true"><span>{{ curve[0]![0].slice(0, 4) }}</span><span>{{ last[0].slice(0, 4) }}</span></p>
    </div>
    <p class="muted day">{{ text.flat }}</p>
  </figure>
</template>

<style scoped>
.curve {
  display: grid;
  gap: 16px;
  margin: 0;
}

h3 {
  font-size: 1rem;
}

.legend {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 20px;
  margin-top: 8px;
  padding: 0;
  font-size: 0.9rem;
  list-style: none;
}

.legend li {
  display: flex;
  align-items: center;
  gap: 8px;
}

.legend b {
  font-family: var(--font-mono);
  font-weight: 500;
}

.key {
  width: 18px;
  border-top: 3px solid var(--accent);
}

.key--hold {
  border-top: 3px dashed var(--muted);
}

.day {
  font-size: 0.8rem;
}

.plot {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  column-gap: 10px;
}

.axis {
  position: relative;
  width: 58px;
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.7rem;
}

.axis span {
  position: absolute;
  right: 0;
  line-height: 1;
  transform: translateY(-50%);
}

.area {
  touch-action: pan-y;
}

svg {
  width: 100%;
  height: clamp(200px, 40vw, 300px);
  overflow: visible;
}

svg * {
  fill: none;
  vector-effect: non-scaling-stroke;
}

.grid {
  stroke: var(--line);
  opacity: 0.6;
}

.grid--zero {
  stroke: var(--muted);
}

.line {
  stroke: var(--accent);
  stroke-width: 2;
  stroke-linejoin: round;
}

.line--hold {
  stroke: var(--muted);
  stroke-dasharray: 5 3;
}

.cross {
  stroke: var(--fg);
}

.dates {
  display: flex;
  grid-column: 2;
  justify-content: space-between;
  margin-top: 8px;
  font-family: var(--font-mono);
  font-size: 0.7rem;
}
</style>
