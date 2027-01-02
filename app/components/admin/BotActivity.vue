<script setup lang="ts">
// The last thing the ICT + SMC bot reported.
import type { SignalBot } from '~/utils/signalBot'
import { adminText } from '~/data/admin'

defineProps<{ status: SignalBot['ictStatus']; paper: boolean }>()
const text = adminText.bots
</script>

<template>
  <BotSection v-bind="text.sections.activity">
    <div v-if="status" role="status">
      <strong>{{ status.mode }} · {{ status.timeframe }} · {{ status.label }}</strong>
      <p class="help">{{ status.summary }}</p>
      <p class="help">{{ new Date(status.time * 1000).toLocaleString() }}</p>
    </div>
    <p v-else class="help">{{ text.activityEmpty }}</p>
    <NuxtLink v-if="paper" to="/admin?section=paper" class="text-link">{{ text.paperLink }} <span aria-hidden="true">→</span></NuxtLink>
  </BotSection>
</template>
