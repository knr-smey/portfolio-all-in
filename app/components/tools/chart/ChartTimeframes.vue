<script setup lang="ts">
// Trend, RSI and rating on several timeframes. A timeframe's name opens it on the chart.
import type { ChartAnalysis } from '~/types/chart'

defineProps<{ rows: ChartAnalysis['timeframes']; bias: ChartAnalysis['bias'] }>()
defineEmits<{ select: [timeframe: string] }>()
const { text: chartText, word } = useChartLanguage()
const text = computed(() => chartText.value.analysis)

const ratingClass = (label: string) => (label.includes('BUY') ? 'is-up' : label.includes('SELL') ? 'is-down' : '')
</script>

<template>
  <ChartPanel :title="text.timeframes" :note="text.agree(bias.agree, bias.of ?? rows.length)">
    <table>
      <thead>
        <tr><th v-for="column in text.columns" :key="column" scope="col">{{ column }}</th></tr>
      </thead>
      <tbody>
        <tr v-for="row in rows" :key="row.timeframe">
          <td><button type="button" class="open" @click="$emit('select', row.timeframe)">{{ word(row.label) }}</button></td>
          <td :class="{ 'is-up': row.trend === 'UP', 'is-down': row.trend === 'DOWN' }">{{ word(row.trend) }}</td>
          <td>{{ formatNumber(row.rsi, 1) }}</td>
          <td :class="ratingClass(row.rating_label)">{{ word(row.rating_label) }}</td>
        </tr>
      </tbody>
    </table>
  </ChartPanel>
</template>

<style scoped>
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.82rem;
}

th {
  color: var(--muted);
  font-weight: 500;
}

th,
td {
  padding: 8px 8px 8px 0;
  border-bottom: 1px solid var(--line);
  text-align: left;
}

.open {
  padding: 0;
  border: 0;
  background: none;
  font-weight: 600;
  text-decoration: underline;
  text-decoration-color: var(--muted);
  text-underline-offset: 3px;
}
</style>
