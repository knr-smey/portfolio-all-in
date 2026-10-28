<script setup lang="ts">
import { findTool } from '~/data/tools'
import { toolsPageText as text } from '~/data/tools/page'

const components = {
  'remove-bg': defineAsyncComponent(() => import('~/components/tools/remove-bg/BackgroundRemover.vue')),
  'video-downloader': defineAsyncComponent(() => import('~/components/tools/video/VideoDownloader.vue')),
  'subtitle-generator': defineAsyncComponent(() => import('~/components/tools/subtitle/SubtitleGenerator.vue')),
}

const route = useRoute()
const found = findTool(String(route.params.slug))
const foundComponent = found ? components[found.slug as keyof typeof components] : undefined

if (!found || !foundComponent) {
  throw createError({ statusCode: 404, statusMessage: 'Tool not found', fatal: true })
}

const tool = found
const component = foundComponent

const title = `${tool.name} · Free tool by Rak Smey`
useSeoMeta({
  title,
  description: tool.description,
  ogTitle: title,
  ogDescription: tool.description,
  twitterCard: 'summary_large_image',
})

const { show } = useToast()
async function copyLink() {
  if (await copyText(window.location.href)) show(text.linkCopied)
}
</script>

<template>
  <section class="tool-page">
    <NuxtLink to="/tools" class="back">{{ text.back }}</NuxtLink>
    <header class="head">
      <div>
        <h1 class="title">{{ tool.name }}</h1>
        <p class="desc">{{ tool.description }}</p>
      </div>
      <button type="button" class="btn" @click="copyLink">{{ text.copyLink }}</button>
    </header>
    <component :is="component" />
  </section>
</template>

<style scoped>
.tool-page {
  padding-block: 32px 96px;
}

.back {
  display: inline-block;
  margin-bottom: 32px;
  color: var(--muted);
  text-decoration: none;
}

.back:hover {
  color: var(--fg);
}

.head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-end;
  gap: 16px 24px;
  margin-bottom: 32px;
}

.title {
  font-size: clamp(2rem, 6vw, 3.4rem);
  font-weight: 800;
}

.desc {
  max-width: 560px;
  margin-top: 8px;
  color: var(--muted);
}
</style>
