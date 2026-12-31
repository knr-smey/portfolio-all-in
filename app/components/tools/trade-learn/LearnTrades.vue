<script setup lang="ts">
import type { PaperTrade } from '~/types/tradeLearn'

const props = defineProps<{ title: string; trades: PaperTrade[]; decimals: number }>()
const { text: all } = useTradeLearn()
const text = all.results.list

const newestFirst = computed(() => [...props.trades].reverse())
const time = (iso?: string) => (iso ? iso.slice(0, 16).replace('T', ' ') : '—')
const result = (t: PaperTrade) => (t.returnPct == null ? text.open : t.returnPct > 0 ? text.win : text.loss)
</script>

<template>
  <LearnTable :title="title" :columns="text.columns" tall>
    <tr v-for="t in newestFirst" :key="t.signalTime">
      <td>{{ time(t.entryTime) }}</td>
      <td>{{ formatNumber(t.entry, decimals) }}</td>
      <td>{{ formatNumber(t.stop, decimals) }}</td>
      <td>{{ formatNumber(t.target, decimals) }}</td>
      <td>{{ time(t.exitTime) }}</td>
      <td>{{ formatNumber(t.exit, decimals) }}</td>
      <td>{{ result(t) }}</td>
      <td :class="gainClass(t.returnPct)">{{ t.returnPct == null ? '—' : `${formatSigned(t.returnPct)}%` }}</td>
    </tr>
  </LearnTable>
</template>
