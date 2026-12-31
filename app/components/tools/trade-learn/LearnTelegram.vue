<script setup lang="ts">
// The button stays off until telegramUrl is filled in, because the channel is private.
import { telegramUrl } from '~/data/tools/trade-learn'

const { text } = useTradeLearn()
</script>

<template>
  <a v-if="telegramUrl" :href="telegramUrl" class="btn" target="_blank" rel="noopener noreferrer">{{ text.home.telegram }} ↗</a>
  <button v-else type="button" class="btn" disabled aria-describedby="telegram-note">{{ text.home.telegramPrivate }}</button>
</template>
