<script setup lang="ts">
// How the sent Telegram signals ended: totals per strategy, then the newest ones.
import type { BotResults, SignalBot } from '~/utils/signalBot'
import { adminText } from '~/data/admin'

const props = defineProps<{ market: SignalBot['market']; /** This page is on screen */ open: boolean }>()
const text = adminText.bots.results
const names = adminText.bots.strategies
const { status } = useAdmin()
const results = ref<BotResults>()
const failed = ref(false)

async function load() {
  failed.value = false
  try {
    results.value = await adminFetch<BotResults>(`signal-bots/${props.market}/results`)
  } catch (err) {
    if ([401, 419].includes(apiError(err).status ?? 0)) status.value = 'expired'
    else failed.value = true
  }
}

let timer: ReturnType<typeof setInterval> | undefined
watch(() => props.open, (open) => {
  clearInterval(timer)
  if (!open) return
  load()
  timer = setInterval(() => !document.hidden && status.value === 'in' && load(), 60_000)
}, { immediate: true })
onBeforeUnmount(() => clearInterval(timer))

const signed = (value: number | null) => (value == null ? '—' : `${value > 0 ? '+' : ''}${value.toFixed(2)}`)
const usd = (value: number | null) => (value == null ? '—' : value.toLocaleString('en-US', { style: 'currency', currency: 'USD', signDisplay: 'exceptZero' }))
const tone = (value: number | null) => (!value ? '' : value > 0 ? 'gain' : 'loss')
</script>

<template>
  <section class="card results">
    <header>
      <h2>{{ text.title }}</h2>
      <p class="muted">{{ text.intro }}</p>
    </header>
    <p v-if="failed" class="error" role="alert">{{ text.error }} <button type="button" class="btn btn--small" @click="load">{{ adminText.bots.retry }}</button></p>
    <div v-else-if="!results" class="lines" role="status">
      <span class="visually-hidden">{{ adminText.loading }}</span>
      <SkeletonBar v-for="i in 3" :key="i" />
    </div>
    <p v-else-if="!results.latest.length" class="muted">{{ text.empty }}</p>
    <template v-else>
      <PaperTable v-if="results.totals.length" :label="text.title" :columns="text.totals">
        <tr v-for="t in results.totals" :key="t.strategy + t.timeframe">
          <td>{{ names[t.strategy].name }} · {{ t.timeframe }}</td>
          <td>{{ t.count }}</td>
          <td>{{ ((100 * t.wins) / t.count).toFixed(0) }}%</td>
          <td :class="tone(t.net)">{{ signed(t.net) }}</td>
          <td :class="tone(t.usd)">{{ usd(t.usd) }}</td>
        </tr>
      </PaperTable>
      <PaperTable :label="text.title" :columns="text.columns">
        <tr v-for="s in results.latest" :key="s.strategy + s.timeframe + s.time">
          <td>{{ new Date(s.time * 1000).toLocaleString() }}</td>
          <td>{{ s.side ?? '—' }} · {{ s.timeframe }}</td>
          <td>{{ names[s.strategy].name }}</td>
          <td>{{ s.open ? text.open : text.names[s.result ?? ''] ?? s.result }}</td>
          <td :class="tone(s.net)">{{ signed(s.net) }}</td>
          <td :class="tone(s.usd)">{{ usd(s.usd) }}</td>
        </tr>
      </PaperTable>
    </template>
  </section>
</template>

<style scoped>
.results { display: grid; grid-template-columns: minmax(0, 1fr); gap: 20px; margin-bottom: 32px; padding: clamp(16px, 3vw, 24px); }
.lines { display: grid; gap: 14px; }
h2 { margin-bottom: 4px; font-size: 1.1rem; }
</style>
