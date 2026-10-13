<script setup lang="ts">
// Pauses the render loop while the browser tab is hidden.
import { useLoop } from '@tresjs/core'

const { start, stop } = useLoop()

function onVisibility() {
  if (document.hidden) stop()
  else start()
}

onMounted(() => document.addEventListener('visibilitychange', onVisibility))
onBeforeUnmount(() => document.removeEventListener('visibilitychange', onVisibility))
</script>

<template>
  <slot />
</template>
