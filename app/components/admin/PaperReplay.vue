<script setup lang="ts">
// Each exit rule on three years of old prices. Made by backend-chart-api/ict_backtest.py --management (docs/btc-ict.md).
import replay from '~/data/ictReplay.json'
import { paperText } from '~/data/paper'
import { paperTone } from '~/utils/paper'
import { PAPER_EXITS } from '~/utils/signalBot'

const text = paperText.replay
const timeframe = ref('15m')
const score = ref(80)
const period = ref('2025-12-01')
const rows = computed(() => replay.filter((r) => r.tf === timeframe.value && r.score === score.value && r.period === period.value))
</script>

<template>
  <section class="card replay">
    <h2>{{ text.title }}</h2>
    <p class="muted">{{ text.intro }}</p>
    <div class="choices">
      <select v-model="timeframe" class="input" :aria-label="text.timeframe"><option>5m</option><option>15m</option></select>
      <select v-model="score" class="input" :aria-label="text.score">
        <option v-for="value in [70, 80]" :key="value" :value="value">{{ text.scoreAtLeast(value) }}</option>
      </select>
      <select v-model="period" class="input" :aria-label="text.period">
        <option v-for="(name, start) in text.periods" :key="start" :value="start">{{ name }}</option>
      </select>
    </div>
    <PaperTable :label="text.title" :columns="text.columns">
      <tr v-for="r in rows" :key="r.mode">
        <td>{{ PAPER_EXITS[r.mode] }}</td>
        <td>{{ r.trades }}</td>
        <td>{{ r.win == null ? '—' : `${r.win}%` }}</td>
        <td :class="paperTone(r.total)">{{ r.total }}</td>
        <td>{{ r.dd }}</td>
      </tr>
    </PaperTable>
    <p>{{ text.warning }}</p>
    <p class="muted">{{ text.rules }}</p>
  </section>
</template>

<style scoped>
.replay { display: grid; grid-template-columns: minmax(0, 1fr); gap: 16px; padding: 20px; }
.choices { display: flex; flex-wrap: wrap; gap: 12px; }
.choices .input { width: auto; max-width: 100%; }
h2 { font-size: 1.1rem; }
</style>
