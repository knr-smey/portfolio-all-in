<script setup lang="ts">
import { site } from '~/data/site'
// The chart is a full-screen app with its own sidebar, so it has its own page instead of using [slug].vue.
import { findTool } from '~/data/tools'

definePageMeta({ layout: false })

const tool = findTool('chart')
if (!tool) throw createError({ statusCode: 404, statusMessage: 'Tool not found', fatal: true })
const title = `${tool.name} · Free tool by ${site.name}`
useSeoMeta({
  title,
  description: tool.description,
  ogImage: tool.socialCard ? absoluteUrl(tool.socialCard) : undefined,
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
