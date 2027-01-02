<script setup lang="ts">
// Top of a bot's page: the on/off switch, what the saved bot does, and today's count.
import type { SignalBot } from '~/utils/signalBot'
import { adminText } from '~/data/admin'

const props = defineProps<{ bot: SignalBot; /** The unsaved choice, for the switch's label */ paper: boolean; resetting: boolean }>()
defineEmits<{ reset: [] }>()
const enabled = defineModel<boolean>('enabled', { required: true })

const text = adminText.bots
const savedPaper = computed(() => props.bot.strategy === 'ict' && props.bot.ict?.mode === 'paper')
const full = computed(() => props.bot.dailyLimit > 0 && props.bot.sentToday >= props.bot.dailyLimit)
const losing = computed(() => props.bot.dailyLossLimit != null && props.bot.dailyLossLimit !== '' && props.bot.todayR <= -props.bot.dailyLossLimit)
const today = computed(() => `${props.bot.todayR > 0 ? '+' : ''}${props.bot.todayR.toFixed(2)}R`)
const state = computed(() => {
  const { enabled: on, error, running } = props.bot
  if (!on) return { label: text.status.off, color: '' }
  if (error) return { label: text.status.problem(error), color: 'is-bad' }
  if (!running) return { label: text.status.notRunning, color: 'is-bad' }
  return { label: savedPaper.value ? text.status.paper : text.status.on, color: 'is-good' }
})
const summary = computed(() => {
  const { strategy, timeframe, dailyLimit } = props.bot
  const candles = text.timeframes[timeframe]
  return savedPaper.value ? text.summary.paper(candles) : text.summary.telegram(text.strategies[strategy ?? 'ema'].name, candles, dailyLimit)
})
</script>

<template>
  <section class="card status">
    <div class="about">
      <p class="state" :class="state.color" role="status">{{ state.label }}</p>
      <p v-if="bot.enabled" class="muted">{{ summary }}</p>
      <strong v-if="bot.signalOnly && !savedPaper">Signal Only · No position sizing</strong>
      <label class="switch">
        <input v-model="enabled" type="checkbox" role="switch" />
        <strong>{{ paper ? text.enabledPaper : text.enabled }}</strong>
      </label>
    </div>

    <div v-if="!savedPaper" class="count">
      <p class="count__line"><span class="muted">{{ text.count.label }}</span><strong>{{ text.count.value(bot.sentToday, bot.dailyLimit) }}</strong></p>
      <progress v-if="bot.dailyLimit > 0" :max="bot.dailyLimit" :value="Math.min(bot.sentToday, bot.dailyLimit)" :aria-label="text.count.label" />
      <p class="muted">{{ text.count.today(today) }}</p>
      <p v-if="losing && bot.enabled" class="full">{{ text.count.lossLimit }}</p>
      <p v-else-if="full && bot.enabled" class="full">{{ text.count.full }}</p>
      <button v-if="bot.dailyLimit > 0" type="button" class="btn btn--small" :disabled="resetting || !bot.sentToday" @click="$emit('reset')">
        {{ resetting ? text.count.resetting : text.count.reset }}
      </button>
    </div>
  </section>
</template>

<style scoped>
.status { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap: 24px 48px; padding: clamp(16px, 3vw, 24px); }
.about, .count { display: grid; align-content: start; justify-items: start; gap: 12px; }
.state { display: flex; align-items: baseline; gap: 10px; font-weight: 600; font-size: 1.1rem; overflow-wrap: anywhere; }
.state::before { flex: none; width: 10px; height: 10px; border-radius: 50%; background: currentColor; content: ''; }
.state.is-good { color: var(--success); }
.state.is-bad { color: var(--danger); }
.switch { display: flex; align-items: center; gap: 12px; min-height: 44px; cursor: var(--cursor-mac-pointer); }
.switch input { position: relative; flex: none; width: 46px; height: 26px; margin: 0; border: 1px solid var(--muted); border-radius: var(--radius-pill); appearance: none; background: var(--surface-2); cursor: inherit; transition: background 0.2s; }
.switch input::before { position: absolute; top: 3px; left: 3px; width: 18px; height: 18px; border-radius: 50%; background: var(--muted); content: ''; transition: transform 0.2s; }
.switch input:checked { border-color: var(--accent); background: var(--accent); }
.switch input:checked::before { background: var(--bg); transform: translateX(20px); }
.count__line { display: flex; justify-content: space-between; gap: 12px; width: 100%; }
progress { width: 100%; height: 8px; overflow: hidden; border: 0; border-radius: var(--radius-pill); appearance: none; background: var(--line); }
progress::-webkit-progress-bar { background: var(--line); }
progress::-webkit-progress-value { background: var(--accent); }
progress::-moz-progress-bar { background: var(--accent); }
.full { color: var(--warm); font-size: 0.9rem; }
</style>
