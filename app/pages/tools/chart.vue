<script setup lang="ts">
import { site } from '~/data/site'
// The chart is a full-screen app with its own sidebar, so it has its own page instead of using [slug].vue.
import { findTool } from '~/data/tools'

definePageMeta({ layout: false })

const tool = findTool('chart')
if (!tool) throw createError({ statusCode: 404, statusMessage: 'Tool not found', fatal: true })
const catalogReady = useState('catalog-ready', () => false)
const catalogFailed = useState('catalog-failed', () => false)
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
    <ChartTool v-if="catalogReady" />
    <p v-else-if="catalogFailed" role="alert">Could not check tool availability. Please reload the page.</p>
    <p v-else role="status">Checking availability…</p>
  </div>
</template>
