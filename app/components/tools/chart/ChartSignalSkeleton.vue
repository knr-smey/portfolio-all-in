<script setup lang="ts">
// Grey placeholder with the same shape as ChartSignal, so nothing jumps when the data arrives.
// Hidden from screen readers: the chart next to it already says that it is loading.
import { chartText as text } from '~/data/tools/chart'

// Width of each row's value
const now = ['4ch', '5ch', '16ch', '20ch', '9ch', '6ch']
const lots = ['6ch', '6ch', '4ch']
</script>

<template>
  <div class="grid" aria-hidden="true">
    <ChartPanel :title="text.signal.now">
      <div>
        <p class="status"><span class="bar" style="width: 70%" /></p>
        <p class="line"><span class="bar" style="width: 92%" /></p>
        <p class="line"><span class="bar" style="width: 55%" /></p>
      </div>
      <div class="rows">
        <p v-for="(width, i) in now" :key="i" class="line row"><span class="bar" style="width: 9ch" /><span class="bar" :style="{ width }" /></p>
      </div>
    </ChartPanel>

    <ChartPanel :title="text.lots.title">
      <div class="inputs">
        <div v-for="i in 2" :key="i" class="field"><span class="label"><span class="bar" style="width: 60%" /></span><span class="box" /></div>
      </div>
      <div class="rows">
        <p v-for="(width, i) in lots" :key="i" class="line row"><span class="bar" style="width: 11ch" /><span class="bar" :style="{ width }" /></p>
      </div>
      <p class="note"><span class="bar" style="width: 85%" /></p>
    </ChartPanel>

    <ChartPanel :title="text.signal.recent">
      <div class="recent">
        <div v-for="i in 8" :key="i" class="signal">
          <span class="bar" style="width: 4ch" /><span class="bar" style="width: 16ch" /><span class="bar" style="width: 9ch" />
        </div>
      </div>
    </ChartPanel>
  </div>
</template>

<style scoped>
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr));
  gap: 16px;
}

.bar {
  display: inline-block;
  max-width: 100%;
  height: 0.75em;
  border-radius: 4px;
  background: var(--line);
  animation: pulse 1.4s ease-in-out infinite alternate;
}

.status {
  margin-bottom: 6px;
  font-size: 1.1rem;
}

.line {
  font-size: 0.9rem;
}

.rows {
  display: grid;
  gap: 10px;
}

/* An invisible character keeps the height of a line of text */
.row::before {
  content: '\200b';
  width: 0;
}

.row {
  display: flex;
  align-items: center;
}

.row .bar:last-child {
  margin-left: auto;
}

.inputs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.label {
  font-size: 0.875rem;
}

.box {
  height: 46px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
}

.note {
  min-height: 1.4rem;
  font-size: 0.8rem;
}

.recent {
  display: grid;
  gap: 12px;
  font-size: 0.85rem;
}

.signal {
  display: grid;
  grid-template-columns: 40px 1fr auto;
  align-items: center;
  gap: 8px;
  height: 2.45rem; /* price and time */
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
  .bar {
    animation: none;
    opacity: 0.7;
  }
}
</style>
