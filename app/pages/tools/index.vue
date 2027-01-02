<script setup lang="ts">
import { site } from '~/data/site'
import { tools } from '~/data/tools'
import { toolsPageText as text } from '~/data/tools/page'

useSeoMeta({
  title: `${text.title} · ${site.name}`,
  description: text.intro,
  ogTitle: `${text.title} · ${site.name}`,
  ogDescription: text.intro,
})
</script>

<template>
  <section class="tools-page">
    <header class="head">
      <h1 class="page-title">{{ text.title }}</h1>
      <p class="lead">{{ text.intro }}</p>
    </header>
    <p v-if="!tools.length" class="muted">No tools are available right now.</p>
    <div v-else class="grid">
      <ToolCard v-for="tool in tools" :key="tool.slug" :tool="tool" heading-level="h2" />
    </div>
  </section>
</template>

<style scoped>
.tools-page {
  padding-block: clamp(20px, 3vw, 32px) 112px;
}

.head {
  display: grid;
  gap: 16px;
  max-width: 640px;
  margin-bottom: clamp(28px, 4vw, 40px);
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr));
  gap: 16px;
}
</style>
