<script setup lang="ts">
import { tools } from '~/data/tools'
import { sections } from '~/data/site'
</script>

<template>
  <section class="section" aria-labelledby="tools-title">
    <p class="eyebrow" data-reveal>{{ sections.tools.eyebrow }}</p>
    <h2 id="tools-title" class="section-title" data-reveal>{{ sections.tools.title }}</h2>
    <div class="grid">
      <ToolCard v-for="tool in tools" :key="tool.slug" :tool="tool" data-reveal />
    </div>
    <NuxtLink to="/tools" class="btn all" data-reveal>{{ sections.tools.allLink }}</NuxtLink>
  </section>
</template>

<style scoped>
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
  gap: 20px;
}

.all {
  margin-top: 32px;
}
</style>
