<script setup lang="ts">
// The chart is a full-screen app with its own sidebar, so it has its own page instead of using [slug].vue.
import { findTool } from '~/data/tools'

definePageMeta({ layout: false })

const tool = findTool('chart')!
const title = `${tool.name} · Free tool by Rak Smey`
useSeoMeta({
  title,
  description: tool.description,
  ogTitle: title,
  ogDescription: tool.description,
  twitterCard: 'summary_large_image',
})
</script>

<template>
  <div>
    <SkipLink />
    <ChartTool />
  </div>
</template>
