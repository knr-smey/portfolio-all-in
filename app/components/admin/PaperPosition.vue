<script setup lang="ts">
// The open paper trade, or what has to happen before there is one.
import { paperText } from '~/data/paper'
import { paperExit, paperUsd, type IctPaperTrade } from '~/utils/paper'

const props = defineProps<{ trade?: IctPaperTrade; active: boolean }>()
const text = paperText.position
const usesFirstTarget = computed(() => !['fixed', 'structure'].includes(props.trade?.plan.management ?? 'fixed'))
const remaining = computed(() => (Number(props.trade?.plan.quantity) - Number(props.trade?.plan.partial_qty ?? 0)).toFixed(6))
</script>

<template>
  <section class="card position">
    <h2>{{ text.title }}</h2>
    <template v-if="trade">
      <strong>{{ trade.plan.side }} · {{ trade.tf }} · {{ paperExit(trade) }} · {{ trade.plan.score }}/100</strong>
      <div class="levels">
        <span>{{ text.entry }} {{ paperUsd(trade.plan.entry) }}</span>
        <span>{{ text.stop }} {{ paperUsd(trade.plan.stop) }}</span>
        <span v-if="usesFirstTarget && trade.plan.tp1">{{ text.firstTarget }} {{ paperUsd(trade.plan.tp1) }}</span>
        <span>{{ text.target }} {{ paperUsd(trade.plan.target) }}</span>
      </div>
      <p>{{ text.size(remaining, paperUsd(Number(trade.plan.realized ?? 0))) }}</p>
    </template>
    <p v-else class="muted">{{ active ? text.none : text.start }}</p>
  </section>
</template>

<style scoped>
.position { display: grid; gap: 16px; padding: 20px; }
.levels { display: flex; flex-wrap: wrap; gap: 12px; }
h2 { font-size: 1.1rem; }
</style>
