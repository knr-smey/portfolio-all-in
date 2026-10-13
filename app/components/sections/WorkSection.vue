<script setup lang="ts">
import { projects } from '~/data/projects'
import { sections } from '~/data/site'
</script>

<template>
  <section id="work" class="section" aria-labelledby="work-title">
    <p class="eyebrow" data-reveal>{{ sections.work.eyebrow }}</p>
    <h2 id="work-title" class="section-title" data-reveal>{{ sections.work.title }}</h2>
    <div class="grid">
      <ProjectCard v-for="project in projects" :key="project.slug" :project="project" data-reveal />
    </div>
  </section>
</template>

<style scoped>
.grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 24px;
}

@media (max-width: 819px) {
  .grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
