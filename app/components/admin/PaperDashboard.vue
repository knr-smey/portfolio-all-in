<script setup lang="ts">
// BTC paper trading account: simulated trades of the ICT + SMC bot. No exchange orders.
import { paperText as text } from '~/data/paper'
import { paperStats, paperTone, paperUsd, type PaperAccount } from '~/utils/paper'

const { status } = useAdmin()
const { ask } = useConfirm()
const account = ref<PaperAccount>()
const busy = ref(false)
const error = ref('')
const trades = computed(() => account.value?.history ?? [])
const open = computed(() => trades.value.find((t) => !t.result))
const closed = computed(() => trades.value.filter((t) => t.result))
const stats = computed(() => paperStats(trades.value))
const state = computed(() => {
  if (!account.value?.active) return text.off
  return account.value.running && !account.value.error ? text.on : text.waiting
})

async function load(reset = false) {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    account.value = await adminFetch<PaperAccount>(reset ? 'paper/reset' : 'paper', { method: reset ? 'POST' : 'GET' })
  } catch (err) {
    const code = apiError(err).status
    if (code === 401 || code === 419) status.value = 'expired'
    else error.value = code === 409 ? text.resetBlocked : adminError(err)
  } finally {
    busy.value = false
  }
}

async function restart() {
  if (account.value && (await ask(text.confirmReset(paperUsd(account.value.budgetBalance))))) await load(true)
}

let timer: ReturnType<typeof setInterval>
onMounted(() => {
  load()
  timer = setInterval(() => !document.hidden && load(), 60_000)
})
onBeforeUnmount(() => clearInterval(timer))
</script>

<template>
  <div class="paper">
    <div class="row">
      <strong v-if="account">{{ state }}</strong>
      <NuxtLink to="/admin?section=bots" class="btn btn--small">{{ text.settings }}</NuxtLink>
      <button type="button" class="btn btn--small" :disabled="busy" @click="load()">{{ text.refresh }}</button>
      <button type="button" class="btn btn--small" :disabled="busy || !!open || !account" :aria-describedby="open ? 'paper-reset-note' : undefined" @click="restart">{{ text.reset }}</button>
    </div>
    <p v-if="open" id="paper-reset-note" class="muted">{{ text.resetBlocked }}</p>
    <p v-if="error || account?.error" role="alert" class="error">{{ error || account?.error }}</p>
    <p v-if="!account && busy" role="status">{{ text.loading }}</p>

    <template v-if="account">
      <div class="metrics">
        <div class="card"><span>{{ text.balance }}</span><b>{{ paperUsd(account.initial + stats.net) }}</b><small>{{ text.startedAt(paperUsd(account.initial)) }}</small></div>
        <div class="card"><span>{{ text.net }}</span><b :class="paperTone(stats.net)">{{ paperUsd(stats.net) }}</b><small>{{ text.closed(stats.count) }}</small></div>
        <div class="card"><span>{{ text.winRate }}</span><b>{{ stats.count ? `${((100 * stats.wins) / stats.count).toFixed(1)}%` : '—' }}</b><small>{{ text.wins(stats.wins) }}</small></div>
        <div class="card"><span>{{ text.drawdown }}</span><b>{{ paperUsd(stats.drawdown) }}</b><small>{{ text.drawdownNote }}</small></div>
      </div>
      <p class="muted">{{ text.sizing(paperUsd(account.budgetBalance)) }}</p>
      <PaperPosition :trade="open" :active="account.active" />
      <section v-if="stats.groups.length" class="card rules">
        <h2>{{ text.byRule }}</h2>
        <div v-for="[name, rule] in stats.groups" :key="name" class="row">
          <strong>{{ name }}</strong><span>{{ text.ruleScore(rule.wins, rule.count) }}</span><b :class="paperTone(rule.net)">{{ paperUsd(rule.net) }}</b>
        </div>
      </section>
      <PaperHistory :trades="closed" />
    </template>
    <PaperReplay />
  </div>
</template>

<style scoped>
.paper, .rules { display: grid; grid-template-columns: minmax(0, 1fr); gap: 16px; }
.paper { padding-bottom: 32px; }
.metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 190px), 1fr)); gap: 16px; }
.metrics .card, .rules { min-width: 0; padding: 20px; }
.metrics b { display: block; margin-block: 6px; font-size: 1.4rem; }
.metrics span, small { color: var(--muted); font-weight: 500; }
.row { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; }
h2 { font-size: 1.1rem; }
.gain { color: var(--success); }
.loss { color: var(--danger); }
</style>
