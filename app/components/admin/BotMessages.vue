<script setup lang="ts">
// What the bot sends to Telegram, in which language and how often.
import { BOT_MAX_SIGNALS, type SignalBot, type SignalBotErrors, type SignalBotSettings } from '~/utils/signalBot'
import { adminText } from '~/data/admin'

defineProps<{ market: SignalBot['market']; errors: SignalBotErrors }>()
const draft = defineModel<SignalBotSettings>({ required: true })

const text = adminText.bots
const uid = useId()
</script>

<template>
  <BotSection v-bind="text.sections.messages">
    <div class="pair">
      <div class="field">
        <label :for="`${uid}-limit`">{{ text.dailyLimit }}</label>
        <select
          :id="`${uid}-limit`" v-model="draft.dailyLimit" class="input"
          :aria-invalid="!!errors.dailyLimit" :aria-describedby="`${uid}-limit-note`"
        >
          <option v-for="limit in BOT_MAX_SIGNALS" :key="limit" :value="limit">{{ limit }}</option>
          <option :value="0">{{ text.unlimited }}</option>
        </select>
        <p :id="`${uid}-limit-note`" :class="errors.dailyLimit ? 'error' : 'help'">{{ errors.dailyLimit ?? (draft.dailyLimit === 0 ? text.unlimitedHelp : text.dailyHelp) }}</p>
      </div>
      <div class="field">
        <label :for="`${uid}-language`">{{ text.language }}</label>
        <select :id="`${uid}-language`" v-model="draft.language" class="input">
          <option v-for="(name, key) in text.languages" :key="key" :value="key">{{ name }}</option>
        </select>
      </div>
    </div>
    <p v-if="market === 'BTCUSD'" class="help">{{ text.btcEntriesOnly }}</p>
    <div v-else>
      <label class="check"><input v-model="draft.sendExits" type="checkbox" /> {{ text.sendExits }}</label>
      <label v-if="draft.strategy !== 'ict'" class="check"><input v-model="draft.sendStatus" type="checkbox" /> {{ text.sendStatus }}</label>
    </div>
  </BotSection>
</template>
