<script setup lang="ts">
// When the bot signals: strategy, timeframe and the extra rules of ICT + SMC.
import { BOT_TIMEFRAMES, ICT_FILTERS, PAPER_EXITS, type SignalBot, type SignalBotErrors, type SignalBotSettings } from '~/utils/signalBot'
import { adminText } from '~/data/admin'

const props = defineProps<{ market: SignalBot['market']; errors: SignalBotErrors }>()
const draft = defineModel<SignalBotSettings>({ required: true })

const text = adminText.bots
const uid = useId()
const ICT_TIMEFRAMES = ['5m', '15m'] as const
type IctTimeframe = (typeof ICT_TIMEFRAMES)[number]
const isIct = computed(() => draft.value.strategy === 'ict')
const studied = computed(() => ICT_TIMEFRAMES.includes(draft.value.timeframe as IctTimeframe))
const strategies = (['ema', 'fvg', 'both', 'ict'] as const)
  .filter((key) => key !== 'ict' || props.market === 'BTCUSD')
  .map((key) => ({ key, ...text.strategies[key] }))
const modes = (['paper', 'telegram'] as const).map((key) => ({ key, ...text.modes[key] }))

// ICT starts with fake money, on a timeframe it supports
const strategy = computed({
  get: () => draft.value.strategy,
  set: (now) => {
    draft.value.strategy = now
    if (now !== 'ict') return
    draft.value.ict.mode = 'paper'
    if (!studied.value) draft.value.timeframe = '15m'
  },
})
</script>

<template>
  <BotSection v-bind="text.sections.strategy">
    <BotChoice v-model="strategy" :label="text.sections.strategy.title" hide-label :options="strategies" />
    <p v-if="errors.strategy" class="error">{{ errors.strategy }}</p>

    <div class="field">
      <label :for="`${uid}-timeframe`">{{ text.timeframe }}</label>
      <select :id="`${uid}-timeframe`" v-model="draft.timeframe" class="input" :aria-describedby="`${uid}-timeframe-note`">
        <option v-for="t in BOT_TIMEFRAMES" :key="t" :value="t" :disabled="isIct && !ICT_TIMEFRAMES.includes(t as IctTimeframe)">{{ text.timeframes[t] }}</option>
      </select>
      <div :id="`${uid}-timeframe-note`">
        <p class="help">{{ text.timeframeHelp }}</p>
        <p v-if="market === 'BTCUSD' && !isIct && studied" class="help note">{{ text.lossNote }}</p>
      </div>
    </div>

    <template v-if="isIct">
      <div>
        <BotChoice v-model="draft.ict.mode" :label="text.mode" :options="modes" />
        <p class="help after">{{ text.modeHelp }}</p>
      </div>
      <div class="pair">
        <div class="field">
          <label :for="`${uid}-score`">{{ text.score }}</label>
          <input
            :id="`${uid}-score`" v-model.number="draft.ict.score" class="input" type="number" inputmode="numeric" min="1" max="100" step="1"
            :aria-invalid="!!errors.ict" :aria-describedby="`${uid}-score-note`"
          />
          <p :id="`${uid}-score-note`" :class="errors.ict ? 'error' : 'help'">{{ errors.ict ?? text.scoreHelp[draft.timeframe as IctTimeframe] }}</p>
        </div>
        <div v-if="draft.ict.mode === 'paper'" class="field">
          <label :for="`${uid}-exit`">{{ text.exit }}</label>
          <select :id="`${uid}-exit`" v-model="draft.ict.exit" class="input" :aria-describedby="`${uid}-exit-note`">
            <option v-for="(label, key) in PAPER_EXITS" :key="key" :value="key">{{ label }}</option>
          </select>
          <p :id="`${uid}-exit-note`" class="help">{{ text.exitHelp }}</p>
        </div>
      </div>
      <details>
        <summary>{{ text.filters }}</summary>
        <label v-for="(label, key) in ICT_FILTERS" :key="key" class="check">
          <input v-model="draft.ict.filters" type="checkbox" :value="key" /> {{ label }}
        </label>
        <p class="help after">{{ text.filtersHelp }}</p>
      </details>
    </template>
  </BotSection>
</template>

<style scoped>
.note { margin-top: 6px; color: var(--warm); }
.after { margin-top: 8px; }
summary { min-height: 44px; align-content: center; font-weight: 600; }
</style>
