<script setup lang="ts">
import { findProject, projects } from '~/data/projects'
import { caseStudyText as text } from '~/data/site'

const route = useRoute()
const found = findProject(String(route.params.slug))

if (!found) {
  throw createError({ statusCode: 404, statusMessage: 'Project not found', fatal: true })
}

const project = found

const index = projects.indexOf(project)
const next = projects[(index + 1) % projects.length]!

useSeoMeta({
  title: `${project.title} · Rak Smey`,
  description: project.summary,
  ogTitle: `${project.title} · Rak Smey`,
  ogDescription: project.summary,
  ogImage: absoluteUrl(project.cover),
})

const blocks = [
  { title: text.challenge, body: project.caseStudy.challenge },
  { title: text.solution, body: project.caseStudy.solution },
  { title: text.result, body: project.caseStudy.result },
]
</script>

<template>
  <article class="case" :style="{ '--case-accent': project.accent }">
    <NuxtLink to="/#work" class="back">{{ text.back }}</NuxtLink>

    <header class="case__header">
      <p class="eyebrow">{{ project.year }}</p>
      <h1 class="case__title">{{ project.title }}</h1>
      <p class="case__summary">{{ project.summary }}</p>
      <ul class="case__tags" aria-label="Tags">
        <li v-for="tag in project.tags" :key="tag" class="tag">{{ tag }}</li>
      </ul>
    </header>

    <NuxtImg
      class="case__cover"
      :src="project.cover"
      :alt="`${project.title} cover`"
      width="1200"
      height="800"
      sizes="100vw lg:1072px"
      fetchpriority="high"
      preload
    />

    <div class="case__blocks">
      <section v-for="block in blocks" :key="block.title" class="case__block">
        <h2>{{ block.title }}</h2>
        <p>{{ block.body }}</p>
      </section>
    </div>

    <section class="case__gallery" :aria-label="text.gallery">
      <NuxtImg
        v-for="(src, i) in project.caseStudy.gallery"
        :key="src"
        :src="src"
        :alt="`${project.title} screen ${i + 1}`"
        width="1200"
        height="800"
        sizes="100vw lg:1072px"
        loading="lazy"
        decoding="async"
      />
    </section>

    <NuxtLink :to="`/work/${next.slug}`" class="card next">
      <span class="eyebrow">{{ text.next }}</span>
      <span class="next__title">{{ next.title }} →</span>
    </NuxtLink>
  </article>
</template>

<style scoped>
.case {
  padding-block: 32px 96px;
}

.back {
  display: inline-block;
  color: var(--muted);
  text-decoration: none;
  margin-bottom: 40px;
}

.back:hover {
  color: var(--fg);
}

.case__header {
  max-width: 760px;
}

.case__title {
  margin-block: 8px 16px;
  font-size: clamp(2.4rem, 8vw, 5rem);
  font-weight: 800;
  color: var(--case-accent);
}

.case__summary {
  color: var(--muted);
  font-size: 1.15rem;
}

.case__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 20px;
  padding: 0;
  list-style: none;
}

.case__cover {
  width: 100%;
  margin-block: 48px;
  border-radius: var(--radius);
  border: 1px solid var(--line);
}

.case__blocks {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr));
  gap: 32px;
}

.case__block h2 {
  margin-bottom: 12px;
  font-size: 1.1rem;
  color: var(--case-accent);
}

.case__block p {
  color: var(--muted);
}

.case__gallery {
  display: grid;
  gap: 24px;
  margin-block: 64px;
}

.case__gallery img {
  width: 100%;
  border-radius: var(--radius);
  border: 1px solid var(--line);
}

.next {
  display: grid;
  gap: 8px;
  padding: 32px;
  text-decoration: none;
  transition: border-color 0.3s;
}

.next:hover {
  border-color: var(--case-accent);
}

.next__title {
  font-family: var(--font-display);
  font-size: clamp(1.4rem, 4vw, 2.2rem);
  font-weight: 600;
}
</style>
