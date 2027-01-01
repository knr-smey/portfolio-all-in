<script setup lang="ts">
// Dollar, yields, stocks… and how closely each one moves with this market.
import type { RelatedMarket } from '~/types/chart'

defineProps<{ markets: RelatedMarket[] }>()
const { text: chartText, word } = useChartLanguage()
const text = computed(() => chartText.value.analysis)
</script>

<template>
  <ChartPanel :title="text.related" :note="text.relatedNote">
    <div class="scroll" tabindex="0" role="region" :aria-label="text.related">
      <table>
        <thead>
          <tr><th v-for="column in text.relatedColumns" :key="column" scope="col">{{ column }}</th></tr>
        </thead>
        <tbody>
          <tr v-for="m in markets" :key="m.symbol">
            <th scope="row">{{ word(m.name) }}</th>
            <td>{{ formatNumber(m.price) }}</td>
            <td :class="gainClass(m.change_1d)">{{ formatSigned(m.change_1d) }}%</td>
            <td :class="gainClass(m.change_1m)">{{ formatSigned(m.change_1m) }}%</td>
            <td>{{ formatSigned(m.corr) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </ChartPanel>
</template>

<style scoped>
.scroll {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.85rem;
  white-space: nowrap;
}

th,
td {
  padding: 9px 14px 9px 0;
  border-bottom: 1px solid var(--line);
  text-align: left;
}

thead th {
  color: var(--muted);
  font-weight: 500;
}

tbody th {
  font-weight: 600;
}

td {
  font-family: var(--font-mono);
}
</style>
