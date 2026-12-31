<script setup lang="ts">
// The bot's own paper trades, from the chart API.
import type { LearnMarket } from '~/data/tools/trade-learn/markets'
import type { LiveResults } from '~/types/tradeLearn'

const props = defineProps<{ market: LearnMarket }>()
const { text: all } = useTradeLearn()
const text = all.results.live

const data = ref<LiveResults | null>(null)
const failed = ref(false)

async function load() {
  const market = props.market.id
  data.value = null
  failed.value = false
  try {
    const answer = await $fetch<LiveResults>('/api/chart/learn/results', { query: { market } })
    if (!Array.isArray(answer?.signals)) throw new Error('Not the expected answer')
    if (market === props.market.id) data.value = answer
  } catch {
    if (market === props.market.id) failed.value = true
  }
}
onMounted(load)
watch(() => props.market.id, load)
</script>

<template>
  <LearnPanel :title="text.title" :label="text.label" :intro="text.intro">
    <div v-if="failed" class="failed" role="status">
      <p class="error">{{ text.error }}</p>
      <button type="button" class="btn btn--small" @click="load">{{ text.retry }}</button>
    </div>
    <p v-else-if="!data" role="status">{{ text.loading }}</p>
    <p v-else-if="!data.started">{{ text.notStarted }}</p>
    <p v-else-if="!data.signals.length">{{ text.none(formatDate(data.started)) }}</p>
    <template v-else>
      <p class="muted">{{ text.since(formatDate(data.started), formatDate(data.updated!)) }} {{ text.drawdownNote }}</p>
      <LearnStats v-if="data.summary" :summary="data.summary" />
      <LearnTrades :title="all.results.list.titleLive" :trades="data.signals" :decimals="market.priceDecimals" />
    </template>
  </LearnPanel>
</template>

<style scoped>
.failed {
  display: grid;
  justify-items: start;
  gap: 12px;
}
</style>
