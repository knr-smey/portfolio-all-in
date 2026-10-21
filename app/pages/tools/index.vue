<script setup lang="ts">
import { tools } from '~/data/tools'
import { toolsPageText as text } from '~/data/tools/page'

useSeoMeta({
  title: `${text.title} · Rak Smey`,
  description: text.intro,
  ogTitle: `${text.title} · Rak Smey`,
  ogDescription: text.intro,
})
</script>

<template>
  <section class="tools-page">
    <h1 class="title">{{ text.title }}</h1>
    <p class="intro">{{ text.intro }}</p>
    <div class="grid">
      <ToolCard v-for="tool in tools" :key="tool.slug" :tool="tool" heading-level="h2" />
    </div>
  </section>
</template>

<style scoped>
.tools-page {
  padding-block: 48px 96px;
}

.title {
  font-size: clamp(2.4rem, 8vw, 4.5rem);
  font-weight: 800;
}

.intro {
  max-width: 600px;
  margin-block: 16px 40px;
  color: var(--muted);
  font-size: 1.1rem;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
  gap: 20px;
}
</style>
