<script setup lang="ts">
// Settings of one Telegram bot. Nothing changes until "Save changes".
import { botSettings, validateSignalBot, type SignalBot, type SignalBotErrors } from '~/utils/signalBot'
import { adminText } from '~/data/admin'

const props = defineProps<{ bot: SignalBot }>()
const dirty = defineModel<boolean>('dirty', { default: false })
const emit = defineEmits<{ saved: [bot: SignalBot] }>()

const text = adminText.bots
const toast = useToast()
const { ask } = useConfirm()
const { status: login } = useAdmin()

const draft = ref(botSettings(props.bot))
const paper = computed(() => draft.value.strategy === 'ict' && draft.value.ict.mode === 'paper')
const errors = ref<SignalBotErrors>({})
const message = ref('')
const busy = ref<'save' | 'test' | 'reset' | null>(null)
const root = ref<HTMLElement>()
const editingToken = ref(false)

const saved = computed(() => JSON.stringify(botSettings(props.bot)))
watch([draft, saved], () => (dirty.value = JSON.stringify(draft.value) !== saved.value), { deep: true })
// New settings from the server: show them, unless something here isn't saved yet
watch(saved, (_now, before) => {
  if (JSON.stringify(draft.value) === before) draft.value = botSettings(props.bot)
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
  const settings = { ...draft.value, dailyLossLimit: draft.value.dailyLossLimit === '' ? null : draft.value.dailyLossLimit, btcSpread: draft.value.btcProfile === 'generic' || draft.value.btcSpread === '' ? null : draft.value.btcSpread, token: draft.value.token.trim(), chatId: draft.value.chatId.trim(), topicId: draft.value.topicId.trim() }
  // Keep saved sizing preferences when those fields are hidden.
  if (settings.signalOnly && !paper.value) {
    const saved = botSettings(props.bot)
    settings.accountBalance = saved.accountBalance
    settings.riskPercent = saved.riskPercent
    settings.btcProfile = saved.btcProfile
    settings.btcSpread = saved.btcSpread === '' ? null : saved.btcSpread
  }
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
    toast.show(text.count.done(name))
  })
}

function undo() {
  draft.value = botSettings(props.bot)
  editingToken.value = false
  errors.value = {}
  message.value = ''
}
</script>

<template>
  <form ref="root" class="bot" novalidate :aria-label="text.names[bot.market]" @submit.prevent="save">
    <fieldset class="fields" :disabled="!!busy">
      <BotStatus v-model:enabled="draft.enabled" :bot="bot" :paper="paper" :resetting="busy === 'reset'" @reset="resetCount" />
      <div class="columns">
        <div class="column">
          <BotStrategy v-model="draft" :market="bot.market" :errors="errors" />
          <BotRisk v-if="!paper" v-model="draft" :market="bot.market" :errors="errors" :paper="paper" />
        </div>
        <div class="column">
          <BotActivity v-if="draft.strategy === 'ict'" :status="bot.ictStatus" :paper="paper" />
          <!-- Paper trading has no Telegram groups, so this fills their column -->
          <BotRisk v-if="paper" v-model="draft" :market="bot.market" :errors="errors" :paper="paper" />
          <template v-else>
            <BotTelegram v-model="draft" v-model:editing="editingToken" :bot="bot" :errors="errors" :can-test="canTest" :testing="busy === 'test'" @test="test" />
            <BotMessages v-model="draft" :market="bot.market" :errors="errors" />
          </template>
        </div>
      </div>
    </fieldset>

    <div class="bar">
      <p v-if="message" class="error bar__note" role="alert">{{ message }}</p>
      <p v-else class="muted bar__note" role="status">{{ dirty ? text.saveState.dirty : text.saveState.clean }}</p>
      <button v-if="dirty" type="button" class="btn" :disabled="!!busy" @click="undo">{{ adminText.editor.undo }}</button>
      <button type="submit" class="btn btn--primary" :disabled="!!busy || !dirty">{{ busy === 'save' ? adminText.editor.saving : adminText.editor.save }}</button>
    </div>
  </form>
</template>

<style scoped>
.fields, .columns, .column { display: grid; grid-template-columns: minmax(0, 1fr); align-content: start; gap: 16px; min-width: 0; }
.fields { padding: 0 0 24px; border: 0; }

/* Always in reach, however long the page is */
.bar { position: sticky; bottom: 0; z-index: 10; display: flex; flex-wrap: wrap; align-items: center; gap: 12px; padding-block: 14px calc(14px + env(safe-area-inset-bottom)); border-top: 1px solid var(--line); background: var(--bg); }
.bar__note { flex: 1 1 110px; font-size: 0.9rem; }

@media (min-width: 1100px) {
  .columns { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
