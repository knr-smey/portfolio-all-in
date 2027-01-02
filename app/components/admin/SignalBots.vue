<script setup lang="ts">
// The chart's Telegram bot of one market.
import type { SignalBot } from '~/utils/signalBot'
import { adminText } from '~/data/admin'

const props = defineProps<{ market: SignalBot['market']; /** This section is on screen */ open: boolean }>()
const dirty = defineModel<boolean>('dirty', { default: false })

const text = adminText.bots
const { status } = useAdmin()
const bots = ref<SignalBot[]>([])
const failed = ref(false)
const unsaved = reactive<Record<string, boolean>>({})
watch(unsaved, () => (dirty.value = Object.values(unsaved).some(Boolean)))

async function load() {
  failed.value = false
  try {
    bots.value = (await adminFetch<SignalBot[]>('signal-bots')).filter((bot) => bot.market === props.market)
  } catch (err) {
    if ([401, 419].includes(apiError(err).status ?? 0)) status.value = 'expired'
    else failed.value = true
  }
}

// Fresh status each time the section is opened, and every minute while it stays open
let timer: ReturnType<typeof setInterval> | undefined
watch(() => props.open, (open) => {
  clearInterval(timer)
  if (!open) return
  load()
  timer = setInterval(() => !document.hidden && status.value === 'in' && load(), 60_000)
}, { immediate: true })
onBeforeUnmount(() => clearInterval(timer))

const replace = (bot: SignalBot) => (bots.value = bots.value.map((b) => (b.market === bot.market ? bot : b)))
</script>

<template>
  <div class="bots">
    <div v-if="failed" class="failed" role="alert">
      <p class="error">{{ text.loadError }}</p>
      <button type="button" class="btn btn--small" @click="load">{{ text.retry }}</button>
    </div>
    <p v-else-if="!bots.length" class="muted" role="status">{{ adminText.loading }}</p>
    <SignalBotForm v-for="bot in bots" :key="bot.market" v-model:dirty="unsaved[bot.market]" :bot="bot" @saved="replace" />
  </div>
</template>

<style scoped>
.bots {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  max-width: 760px;
  gap: 16px;
  padding-bottom: 32px;
}

.failed {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}
</style>
