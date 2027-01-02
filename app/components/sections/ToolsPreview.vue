<script setup lang="ts">
import { tools } from '~/data/tools'
import { sections } from '~/data/site'
</script>

<template>
  <section v-if="tools.length" class="section" aria-labelledby="tools-title">
    <header class="head" data-reveal>
      <div class="section-head head__text">
        <p class="eyebrow">{{ sections.tools.eyebrow }}</p>
        <h2 id="tools-title" class="section-title">{{ sections.tools.title }}</h2>
      </div>
      <NuxtLink to="/tools" class="text-link">{{ sections.tools.allLink }} <span aria-hidden="true">→</span></NuxtLink>
    </header>
    <div class="grid">
      <ToolCard v-for="tool in tools" :key="tool.slug" :tool="tool" data-reveal />
    </div>
  </section>
</template>

<style scoped>
.head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-end;
  gap: 16px 24px;
  margin-bottom: clamp(40px, 6vw, 64px);
}

.head__text {
  margin-bottom: 0;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr));
  gap: 16px;
}
</style>
