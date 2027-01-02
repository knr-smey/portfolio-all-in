<script setup lang="ts">
// Closed paper trades, newest first.
import { paperText } from '~/data/paper'
import { paperExit, paperTone, paperUsd, stopMoved, type IctPaperTrade } from '~/utils/paper'

const PAGE = 15
const props = defineProps<{ trades: IctPaperTrade[] }>()
const text = paperText.history
const page = ref(0)
const pages = computed(() => Math.max(1, Math.ceil(props.trades.length / PAGE)))
const shown = computed(() => [...props.trades].reverse().slice(page.value * PAGE, (page.value + 1) * PAGE))
// A reset empties the list
watch(pages, (count) => (page.value = Math.min(page.value, count - 1)))
const date = (time: number) => new Date(time * 1000).toLocaleString()
</script>

<template>
  <section class="card history">
    <h2>{{ text.title }}</h2>
    <p v-if="!trades.length" class="muted">{{ text.empty }}</p>
    <PaperTable v-else :label="text.title" :columns="text.columns">
      <tr v-for="t in shown" :key="t.tf + t.time">
        <td>{{ date(t.time) }}</td>
        <td>{{ t.plan.side }} · {{ t.tf }}</td>
        <td>{{ paperExit(t) }}</td>
        <td>{{ paperUsd(t.plan.entry) }}</td>
        <td>{{ t.plan.fill == null ? '—' : paperUsd(t.plan.fill) }}</td>
        <td>{{ stopMoved(t) ? text.movedStop : t.result }}</td>
        <td :class="paperTone(t.pnl ?? 0)">{{ t.pnl == null ? '—' : paperUsd(t.pnl) }}</td>
      </tr>
    </PaperTable>
    <div v-if="pages > 1" class="pager">
      <button type="button" class="btn btn--small" :disabled="!page" @click="page--">{{ text.previous }}</button>
      <button type="button" class="btn btn--small" :disabled="page + 1 >= pages" @click="page++">{{ text.next }}</button>
    </div>
  </section>
</template>

<style scoped>
.history { display: grid; grid-template-columns: minmax(0, 1fr); gap: 16px; padding: 20px; }
.pager { display: flex; gap: 12px; }
h2 { font-size: 1.1rem; }
</style>
