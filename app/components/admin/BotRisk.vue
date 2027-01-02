<script setup lang="ts">
// Balance and risk, which decide the size of each trade. Bitcoin also has account types.
import type { SignalBot, SignalBotErrors, SignalBotSettings } from '~/utils/signalBot'
import { adminText } from '~/data/admin'

const props = defineProps<{ market: SignalBot['market']; errors: SignalBotErrors; paper: boolean }>()
const draft = defineModel<SignalBotSettings>({ required: true })

const text = adminText.bots
const uid = useId()
const signalOnly = computed(() => props.market === 'BTCUSD' && !props.paper && draft.value.signalOnly)
const amount = computed(() => {
  const { accountBalance, riskPercent } = draft.value
  if (!(accountBalance > 0 && riskPercent > 0 && riskPercent <= 100)) return '—'
  const usd = (accountBalance * riskPercent) / 100
  return usd < 0.01 ? '< $0.01' : usd.toLocaleString('en-US', { style: 'currency', currency: 'USD' })
})
</script>

<template>
  <BotSection v-bind="text.sections.risk">
    <div v-if="market === 'BTCUSD' && !paper" class="signal-mode">
      <label class="check">
        <input v-model="draft.signalOnly" type="checkbox" role="switch" />
        <strong>Signal Only</strong>
      </label>
      <p class="help">Send qualifying BTC signals without checking your balance or minimum lot size. Daily limits and estimated trading costs still apply.</p>
      <p v-if="signalOnly" class="help">New results are tracked in R only. Your sizing settings are saved for later.</p>
    </div>
    <div v-if="!signalOnly" class="pair">
      <div class="field">
        <label :for="`${uid}-balance`">{{ text.balance }}</label>
        <input
          :id="`${uid}-balance`" v-model.number="draft.accountBalance" class="input" type="number" min="0.01" step="0.01" inputmode="decimal"
          :aria-invalid="!!errors.accountBalance" :aria-describedby="`${uid}-balance-note`"
        />
        <p v-if="errors.accountBalance" :id="`${uid}-balance-note`" class="error">{{ errors.accountBalance }}</p>
      </div>
      <div class="field">
        <label :for="`${uid}-risk`">{{ text.risk }}</label>
        <input
          :id="`${uid}-risk`" v-model.number="draft.riskPercent" class="input" type="number" min="0.01" max="100" step="0.01" inputmode="decimal"
          :aria-invalid="!!errors.riskPercent" :aria-describedby="`${uid}-risk-note`"
        />
        <p v-if="errors.riskPercent" :id="`${uid}-risk-note`" class="error">{{ errors.riskPercent }}</p>
      </div>
    </div>
    <div v-if="!signalOnly" class="amount">
      <p aria-live="polite"><span>{{ text.riskAmount }}</span> <strong>{{ amount }}</strong></p>
      <p class="help">{{ text.riskHelp }}</p>
    </div>

    <div v-if="!paper" class="field">
      <label :for="`${uid}-loss`">{{ text.lossLimit }}</label>
      <input
        :id="`${uid}-loss`" v-model.number="draft.dailyLossLimit" class="input" type="number" min="0.5" max="50" step="0.5" inputmode="decimal"
        :placeholder="text.lossPlaceholder" :aria-invalid="!!errors.dailyLossLimit" :aria-describedby="`${uid}-loss-note`"
      />
      <p :id="`${uid}-loss-note`" :class="errors.dailyLossLimit ? 'error' : 'help'">{{ errors.dailyLossLimit ?? text.lossHelp }}</p>
    </div>

    <template v-if="market === 'BTCUSD' && !signalOnly">
      <div class="field">
        <label :for="`${uid}-broker`">{{ text.broker }}</label>
        <select :id="`${uid}-broker`" v-model="draft.btcProfile" class="input" @change="draft.btcSpread = null">
          <option v-for="(name, key) in text.brokers" :key="key" :value="key">{{ name }}</option>
        </select>
        <p v-if="draft.btcProfile !== 'generic'" class="help">{{ text.lotHelp(draft.btcProfile === 'cent') }}</p>
      </div>
      <div v-if="draft.btcProfile !== 'generic'" class="field">
        <label :for="`${uid}-spread`">{{ text.spread }}</label>
        <input
          :id="`${uid}-spread`" v-model.number="draft.btcSpread" class="input" type="number" min="0.0001" step="0.0001" inputmode="decimal"
          :placeholder="text.spreadPlaceholder" :aria-invalid="!!errors.btcSpread" :aria-describedby="`${uid}-spread-note`"
        />
        <p :id="`${uid}-spread-note`" :class="errors.btcSpread ? 'error' : 'help'">{{ errors.btcSpread ?? text.spreadHelp }}</p>
      </div>
    </template>
  </BotSection>
</template>

<style scoped>
.signal-mode { display: grid; gap: 6px; padding: 16px; border-radius: var(--radius-sm); background: var(--surface-2); }
.signal-mode label { display: flex; align-items: center; gap: 10px; cursor: pointer; }
.signal-mode input { width: 18px; height: 18px; accent-color: var(--accent); }
.amount { padding: 14px 16px; border-radius: var(--radius-sm); background: var(--surface-2); }
.amount p:first-child { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 4px 12px; margin-bottom: 4px; }
.amount strong { font-size: 1.3rem; }
</style>
