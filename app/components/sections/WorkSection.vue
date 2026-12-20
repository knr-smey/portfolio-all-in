<script setup lang="ts">
import { projects } from '~/data/projects'
import { sections } from '~/data/site'
</script>

<template>
  <section id="work" class="section" aria-labelledby="work-title">
    <header class="section-head" data-reveal>
      <p class="eyebrow">{{ sections.work.eyebrow }}</p>
      <h2 id="work-title" class="section-title">{{ sections.work.title }}</h2>
    </header>
    <div class="grid">
      <ProjectCard v-for="project in projects" :key="project.slug" :project="project" data-reveal />
    </div>
  </section>
</template>

<style scoped>
.grid {
  display: grid;
  border-top: 1px solid var(--line);
}
</style>
