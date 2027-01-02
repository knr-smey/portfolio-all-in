<script setup lang="ts">
// The Telegram bot and chat the signals go to, and a button to try them.
import type { SignalBot, SignalBotErrors, SignalBotSettings } from '~/utils/signalBot'
import { adminText } from '~/data/admin'

const props = defineProps<{ bot: SignalBot; errors: SignalBotErrors; canTest: boolean; testing: boolean }>()
defineEmits<{ test: [] }>()
const draft = defineModel<SignalBotSettings>({ required: true })
const editing = defineModel<boolean>('editing', { required: true })

const text = adminText.bots
const uid = useId()
const tokenNote = computed(() => (!props.bot.tokenEnd ? text.tokenHelp : editing.value ? text.tokenKeep : text.tokenSaved))
</script>

<template>
  <BotSection v-bind="text.sections.telegram">
    <div class="field">
      <label :for="`${uid}-token`">{{ text.token }}</label>
      <SignalBotToken :id="`${uid}-token`" v-model="draft.token" v-model:editing="editing" :saved="bot.tokenEnd" :invalid="!!errors.token" :describedby="`${uid}-token-note`" />
      <p :id="`${uid}-token-note`" :class="errors.token ? 'error' : 'help'">{{ errors.token ?? tokenNote }}</p>
    </div>
    <div class="field">
      <label :for="`${uid}-chat`">{{ text.chatId }}</label>
      <input
        :id="`${uid}-chat`" v-model="draft.chatId" class="input" autocomplete="off" spellcheck="false"
        :placeholder="text.chatPlaceholder" :aria-invalid="!!errors.chatId" :aria-describedby="`${uid}-chat-note`"
      />
      <p :id="`${uid}-chat-note`" :class="errors.chatId ? 'error' : 'help'">{{ errors.chatId ?? text.chatHelp }}</p>
    </div>
    <div class="field">
      <label :for="`${uid}-topic`">{{ text.topicId }}</label>
      <input
        :id="`${uid}-topic`" v-model="draft.topicId" class="input" inputmode="numeric" autocomplete="off"
        :placeholder="text.topicPlaceholder" :aria-invalid="!!errors.topicId" :aria-describedby="`${uid}-topic-note`"
      />
      <p :id="`${uid}-topic-note`" :class="errors.topicId ? 'error' : 'help'">{{ errors.topicId ?? text.topicHelp }}</p>
    </div>
    <div class="test">
      <button type="button" class="btn btn--small" :disabled="!canTest || testing" @click="$emit('test')">{{ testing ? text.testing : text.test }}</button>
      <p v-if="!canTest" class="help">{{ text.testFirst }}</p>
    </div>
  </BotSection>
</template>

<style scoped>
.test { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 14px; }
</style>
