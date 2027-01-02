<script setup lang="ts">
import { site } from '~/data/site'
import type { Component } from 'vue'
import { findTool } from '~/data/tools'
import ToolSkeleton from '~/components/tools/ToolSkeleton.vue'

// Each tool's code loads on its own. On a slow connection the page opens straight away with a
// skeleton while the tool downloads; the delay keeps it from flashing when the code arrives quickly.
// suspensible: false stops Nuxt from holding the whole page back until the tool has loaded.
const lazyTool = (loader: () => Promise<Component>) =>
  defineAsyncComponent({ loader, loadingComponent: ToolSkeleton, delay: 200, suspensible: false })

const components = {
  'remove-bg': lazyTool(() => import('~/components/tools/remove-bg/BackgroundRemover.vue')),
  'video-downloader': lazyTool(() => import('~/components/tools/video/VideoDownloader.vue')),
  'subtitle-generator': lazyTool(() => import('~/components/tools/subtitle/SubtitleGenerator.vue')),
}

// Own full-screen layout: no site nav or footer, only Back and the tool
definePageMeta({ layout: 'tool' })

const route = useRoute()
const found = findTool(String(route.params.slug))
const foundComponent = found ? components[found.slug as keyof typeof components] : undefined

if (!found || !foundComponent) {
  throw createError({ statusCode: 404, statusMessage: 'Tool not found', fatal: true })
}

const tool = found
const component = foundComponent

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
  <ToolBar :name="tool.name" />
  <section class="container tool-page">
    <header class="head">
      <h1 class="head__title">{{ tool.name }}</h1>
      <p class="muted">{{ tool.description }}</p>
    </header>
    <component :is="component" v-if="catalogReady" />
    <p v-else-if="catalogFailed" role="alert">Could not check tool availability. Please reload the page.</p>
    <p v-else role="status">Checking availability…</p>
  </section>
</template>

<style scoped>
.tool-page {
  display: grid;
  gap: 28px;
  padding-top: clamp(28px, 5vw, 48px);
}

.head {
  display: grid;
  gap: 8px;
  max-width: 640px;
}

.head__title {
  font-size: clamp(1.5rem, 4vw, 2rem);
}
</style>
