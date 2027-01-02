<script setup lang="ts">
// Settings of one Telegram bot. Nothing changes until "Save changes".
import { BOT_MAX_SIGNALS, BOT_TIMEFRAMES, ICT_FILTERS, PAPER_EXITS, botSettings, validateSignalBot, type SignalBot, type SignalBotErrors } from '~/utils/signalBot'
import { adminText } from '~/data/admin'

const props = defineProps<{ bot: SignalBot }>()
const dirty = defineModel<boolean>('dirty', { default: false })
const emit = defineEmits<{ saved: [bot: SignalBot] }>()

const text = adminText.bots
const uid = useId()
const toast = useToast()
const { ask } = useConfirm()
const { status: login } = useAdmin()

const draft = ref(botSettings(props.bot))
const paper = computed(() => draft.value.strategy === 'ict' && draft.value.ict.mode === 'paper')
function changeStrategy() {
  if (draft.value.strategy !== 'ict') return
  draft.value.ict.mode = 'paper'
  if (!['5m', '15m'].includes(draft.value.timeframe)) draft.value.timeframe = '15m'
}
const riskAmount = computed(() => {
  const { accountBalance, riskPercent } = draft.value
  if (!(accountBalance > 0 && riskPercent > 0 && riskPercent <= 100)) return '—'
  const amount = accountBalance * riskPercent / 100
  return amount < 0.01 ? '< $0.01' : amount.toLocaleString('en-US', { style: 'currency', currency: 'USD' })
})
const errors = ref<SignalBotErrors>({})
const message = ref('')
const busy = ref<'save' | 'test' | 'reset' | null>(null)
const root = ref<HTMLElement>()
const editingToken = ref(false)
const tokenNote = computed(() => (!props.bot.tokenEnd ? text.tokenHelp : editingToken.value ? text.tokenKeep : text.tokenSaved))

const saved = computed(() => JSON.stringify(botSettings(props.bot)))
watch([draft, saved], () => (dirty.value = JSON.stringify(draft.value) !== saved.value), { deep: true })
// New settings from the server: show them, unless something here isn't saved yet
watch(saved, (_now, before) => {
  if (JSON.stringify(draft.value) === before) draft.value = botSettings(props.bot)
})

const state = computed(() => {
  const { enabled, error, running, sentToday, dailyLimit } = props.bot
  if (!enabled) return { label: text.status.off, color: '' }
  if (error) return { label: text.status.problem(error), color: 'is-bad' }
  if (!running) return { label: text.status.notRunning, color: 'is-bad' }
  if (props.bot.strategy === 'ict' && props.bot.ict?.mode === 'paper') return { label: 'Paper trading · Telegram off', color: 'is-good' }
  return { label: text.status.on(sentToday, dailyLimit), color: 'is-good' }
})
const canTest = computed(() => !paper.value && !dirty.value && !!props.bot.tokenEnd && !!props.bot.chatId)

async function showErrors(found: SignalBotErrors) {
  errors.value = found
  message.value = adminText.editor.checkFields
  await nextTick()
  root.value?.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus()
}

async function run(what: 'save' | 'test' | 'reset', action: () => Promise<void>) {
  message.value = ''
  errors.value = {}
  busy.value = what
  try {
    await action()
  } catch (err) {
    const e = apiError(err)
    if (e.status === 401 || e.status === 419) login.value = 'expired'
    else if (e.errors) await showErrors(e.errors)
    else message.value = adminError(err)
  } finally {
    busy.value = null
  }
}

function save() {
  const settings = { ...draft.value, btcSpread: draft.value.btcProfile === 'generic' || draft.value.btcSpread === '' ? null : draft.value.btcSpread, token: draft.value.token.trim(), chatId: draft.value.chatId.trim(), topicId: draft.value.topicId.trim() }
  const found = validateSignalBot(settings, !!props.bot.tokenEnd)
  if (Object.keys(found).length) return showErrors(found)
  return run('save', async () => {
    const bot = await adminFetch<SignalBot>(`signal-bots/${props.bot.market}`, { method: 'PUT', body: settings })
    draft.value = botSettings(bot)
    editingToken.value = false
    emit('saved', bot)
    toast.show(text.saved)
  })
}

const test = () => run('test', async () => {
  await adminFetch(`signal-bots/${props.bot.market}/test`, { method: 'POST' })
  toast.show(text.tested)
})

async function resetCount() {
  const name = text.names[props.bot.market]
  if (!(await ask(text.confirmReset(name, props.bot.dailyLimit)))) return
  return run('reset', async () => {
    const bot = await adminFetch<SignalBot>(`signal-bots/${props.bot.market}/reset-count`, { method: 'POST' })
    emit('saved', bot)
    toast.show(`${name} signal count reset to 0`)
  })
}

function undo() {
  draft.value = botSettings(props.bot)
  editingToken.value = false
  errors.value = {}
  message.value = ''
}

const describe = (field: keyof SignalBotErrors) => `${uid}-${field}-note`
</script>

<template>
  <form ref="root" class="card bot" novalidate @submit.prevent="save">
    <header>
      <h2 class="bot__name">{{ text.names[bot.market] }}</h2>
      <div class="bot__counter">
        <p class="bot__state" :class="state.color">{{ state.label }}</p>
        <button type="button" class="btn btn--small" :disabled="!!busy || !bot.sentToday" @click="resetCount">
          {{ busy === 'reset' ? 'Resetting…' : 'Reset count to 0' }}
        </button>
      </div>
    </header>

    <fieldset class="bot__fields" :disabled="!!busy">
      <legend class="visually-hidden">{{ text.names[bot.market] }}</legend>
      <label class="check"><input v-model="draft.enabled" type="checkbox" /> <strong>{{ paper ? 'Run paper trading' : text.enabled }}</strong></label>

      <div class="field">
        <label :for="`${uid}-strategy`">{{ text.strategy }}</label>
        <select :id="`${uid}-strategy`" v-model="draft.strategy" @change="changeStrategy" class="input" :aria-describedby="describe('strategy')">
          <option v-for="(name, key) in text.strategies" :key="key" :value="key">{{ name }}</option>
          <option v-if="bot.market === 'BTCUSD'" value="ict">ICT + SMC · BTC</option>
        </select>
        <p :id="describe('strategy')" class="help">{{ draft.strategy === 'ict' ? 'BTC 5m or 15m. Paper mode simulates trades without sending messages or placing orders.' : text.strategyHelp }}</p>
        <p v-if="errors.strategy" class="error">{{ errors.strategy }}</p>
      </div>

      <template v-if="draft.strategy === 'ict'">
        <div class="field">
          <label :for="`${uid}-mode`">Mode</label>
          <select :id="`${uid}-mode`" v-model="draft.ict.mode" class="input">
            <option value="paper">Paper trading</option>
            <option value="telegram">Telegram signals</option>
          </select>
          <p class="help">Changing mode pauses tracking for the other mode.</p>
        </div>
        <div class="field">
          <template v-if="paper">
            <label :for="`${uid}-exit`">Paper exit rules</label>
            <select :id="`${uid}-exit`" v-model="draft.ict.exit" class="input">
              <option v-for="(label, key) in PAPER_EXITS" :key="key" :value="key">{{ label }}</option>
            </select>
            <p class="help">Applies to new simulations only. Compare results in Paper trading.</p>
          </template>
          <label :for="`${uid}-score`">Minimum confirmation score / 100</label>
          <input :id="`${uid}-score`" v-model.number="draft.ict.score" class="input" type="number" min="1" max="100" step="1">
          <p class="help" v-if="draft.timeframe === '5m'">5m lost money in every tested entry variant in Dec 2025–Nov 2026 at $25/BTC total cost.</p>
          <p class="help" v-else>15m replay · Dec 2023–Nov 2026 at $25/BTC with all checks. Score 80 produced 24 trades, 70 produced 52. A lower score can increase drawdown.</p>
          <p v-if="errors.ict" class="error">{{ errors.ict }}</p>
        </div>
        <div>
          <label v-for="(label, key) in ICT_FILTERS" :key="key" class="check">
            <input v-model="draft.ict.filters" type="checkbox" :value="key"> {{ label }}
          </label>
          <p class="help">Structure (15) and net reward/risk (10) are required. Scores scale to 100 using selected checks. Removing a check removes its points only. A zone retest in discount or premium is always required.</p>
        </div>
        <div v-if="bot.ictStatus" role="status">
          <strong>{{ bot.ictStatus.mode }} · {{ bot.ictStatus.timeframe }} · {{ bot.ictStatus.label }}</strong>
          <p class="help">{{ bot.ictStatus.summary }}</p>
          <small>{{ new Date(bot.ictStatus.time * 1000).toLocaleString() }}</small>
        </div>
      </template>
      <template v-if="!paper">
        <div class="field">
          <label :for="`${uid}-token`">{{ text.token }}</label>
          <SignalBotToken
            :id="`${uid}-token`" v-model="draft.token" v-model:editing="editingToken"
            :saved="bot.tokenEnd" :invalid="!!errors.token" :describedby="describe('token')"
          />
          <p :id="describe('token')" :class="errors.token ? 'error' : 'help'">{{ errors.token ?? tokenNote }}</p>
        </div>

        <div class="field">
          <label :for="`${uid}-chat`">{{ text.chatId }}</label>
          <input
            :id="`${uid}-chat`" v-model="draft.chatId" class="input" autocomplete="off" spellcheck="false"
            :placeholder="text.chatPlaceholder" :aria-invalid="!!errors.chatId" :aria-describedby="describe('chatId')"
          />
          <p :id="describe('chatId')" :class="errors.chatId ? 'error' : 'help'">{{ errors.chatId ?? text.chatHelp }}</p>
        </div>

        <div class="field">
          <label :for="`${uid}-topic`">{{ text.topicId }}</label>
          <input
            :id="`${uid}-topic`" v-model="draft.topicId" class="input" inputmode="numeric" autocomplete="off"
            :placeholder="text.topicPlaceholder" :aria-invalid="!!errors.topicId" :aria-describedby="describe('topicId')"
          />
          <p :id="describe('topicId')" :class="errors.topicId ? 'error' : 'help'">{{ errors.topicId ?? text.topicHelp }}</p>
        </div>

      </template>
      <template v-if="bot.market === 'BTCUSD'">
        <div class="field">
          <label :for="`${uid}-broker`">BTC account</label>
          <select :id="`${uid}-broker`" v-model="draft.btcProfile" class="input" @change="draft.btcSpread = null">
            <option value="generic">Default · BTC units</option>
            <option value="standard">Exness Standard · BTCUSD</option>
            <option value="cent">Exness Standard Cent · BTCUSDc (MT5)</option>
          </select>
        </div>
        <div v-if="draft.btcProfile !== 'generic'" class="field">
          <label :for="`${uid}-spread`">MetaTrader spread · Ask − Bid (USD per BTC)</label>
          <input :id="`${uid}-spread`" v-model.number="draft.btcSpread" class="input" type="number" min="0.0001" step="0.0001"
            placeholder="Use server estimate" :aria-invalid="!!errors.btcSpread" />
          <p v-if="errors.btcSpread" class="error">{{ errors.btcSpread }}</p>
          <p class="help">Manual estimate for new alerts and paper trades. No separate commission. ICT adds slippage. Prices still come from Binance.</p>
          <p class="help">Minimum 0.01 lot. Smaller signals are skipped. Enter your balance in USD{{ draft.btcProfile === 'cent' ? ' (1,000 USC = $10)' : '' }}.</p>
        </div>
      </template>
      <div class="pair">
        <div class="field">
          <label :for="`${uid}-balance`">Account balance (USD)</label>
          <input :id="`${uid}-balance`" v-model.number="draft.accountBalance" class="input" type="number" min="0.01"
            step="0.01" inputmode="decimal" :aria-invalid="!!errors.accountBalance" :aria-describedby="describe('accountBalance')" />
          <p v-if="errors.accountBalance" :id="describe('accountBalance')" class="error">{{ errors.accountBalance }}</p>
        </div>
        <div class="field">
          <label :for="`${uid}-risk`">Risk per signal (%)</label>
          <input :id="`${uid}-risk`" v-model.number="draft.riskPercent" class="input" type="number" min="0.01" max="100"
            step="0.01" inputmode="decimal" :aria-invalid="!!errors.riskPercent" :aria-describedby="describe('riskPercent')" />
          <p v-if="errors.riskPercent" :id="describe('riskPercent')" class="error">{{ errors.riskPercent }}</p>
        </div>
        <div class="pair__help">
          <strong aria-live="polite">Estimated risk per signal (1R) · {{ riskAmount }}</strong>
          <p v-if="!paper" class="help">New Telegram alerts show this amount and estimated results. Update the balance manually. The public chart calculator stays separate.</p>
        </div>
      </div>

      <div v-if="!paper" class="field">
        <label :for="`${uid}-limit`">{{ text.dailyLimit }}</label>
        <input
          :id="`${uid}-limit`" v-model.number="draft.dailyLimit" type="number" inputmode="numeric" min="1" :max="BOT_MAX_SIGNALS" class="input"
          :aria-invalid="!!errors.dailyLimit" :aria-describedby="describe('dailyLimit')"
        />
        <p :id="describe('dailyLimit')" :class="errors.dailyLimit ? 'error' : 'help'">{{ errors.dailyLimit ?? text.dailyHelp }}</p>
      </div>

      <div class="pair">
        <div class="field">
          <label :for="`${uid}-timeframe`">{{ text.timeframe }}</label>
          <select :id="`${uid}-timeframe`" v-model="draft.timeframe" class="input" :aria-describedby="describe('timeframe')">
            <option v-for="t in BOT_TIMEFRAMES" :disabled="draft.strategy === 'ict' && !['5m', '15m'].includes(t)" :key="t" :value="t">{{ text.timeframes[t] }}</option>
          </select>
        </div>
        <div class="field">
          <label :for="`${uid}-language`">{{ text.language }}</label>
          <select :id="`${uid}-language`" v-model="draft.language" class="input">
            <option v-for="(name, key) in text.languages" :key="key" :value="key">{{ name }}</option>
          </select>
        </div>
        <p :id="describe('timeframe')" class="help pair__help">{{ text.timeframeHelp }}</p>
      </div>

      <label v-if="!paper" class="check"><input v-model="draft.sendExits" type="checkbox" /> {{ text.sendExits }}</label>
      <label v-if="draft.strategy !== 'ict'" class="check"><input v-model="draft.sendStatus" type="checkbox" /> {{ text.sendStatus }}</label>
    </fieldset>

    <p v-if="message" class="error" role="alert">{{ message }}</p>
    <div class="actions">
      <button type="submit" class="btn btn--primary" :disabled="!!busy || !dirty">{{ busy === 'save' ? adminText.editor.saving : adminText.editor.save }}</button>
      <button v-if="dirty" type="button" class="btn" :disabled="!!busy" @click="undo">{{ adminText.editor.undo }}</button>
      <button v-else-if="!paper" type="button" class="btn" :disabled="!!busy || !canTest" @click="test">{{ busy === 'test' ? text.testing : text.test }}</button>
    </div>
    <p v-if="!paper && !canTest" class="help">{{ text.testFirst }}</p>
  </form>
</template>

<style scoped>
.bot,
.bot__fields {
  display: grid;
  gap: 18px;
  min-width: 0;
}

.bot {
  padding: clamp(16px, 3vw, 24px);
}

.bot__fields {
  padding: 0;
  border: 0;
}

.bot__name {
  font-size: 1.1rem;
}

.bot__counter {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px 12px;
}

.bot__state {
  margin-top: 4px;
  color: var(--muted);
  font-size: 0.9rem;
  overflow-wrap: anywhere;
}

.bot__state.is-good {
  color: var(--success);
}

.bot__state.is-bad {
  color: var(--danger);
}

.check {
  display: flex;
  align-items: baseline;
  gap: 10px;
}

.check input {
  flex: none;
  accent-color: var(--accent);
}

.pair {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px 12px;
}

.pair__help {
  grid-column: 1 / -1;
}

.help {
  overflow-wrap: anywhere;
  color: var(--muted);
  font-size: 0.85rem;
}

.error {
  font-size: 0.875rem;
}

.input[aria-invalid='true'] {
  border-color: var(--danger);
}

.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}
</style>
