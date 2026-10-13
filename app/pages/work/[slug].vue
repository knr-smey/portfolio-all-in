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

// Cover first, then the gallery screens, all in one carousel
const screens = [project.cover, ...project.caseStudy.gallery]

const blocks = [
  { title: text.challenge, body: project.caseStudy.challenge },
  { title: text.solution, body: project.caseStudy.solution },
  { title: text.result, body: project.caseStudy.result },
]
</script>

<template>
  <article class="case" :style="{ '--case-accent-base': project.accent }">
    <NuxtLink to="/#work" class="back">{{ text.back }}</NuxtLink>

    <header class="case__header">
      <div>
        <p class="eyebrow">{{ project.year }}</p>
        <h1 class="case__title">{{ project.title }}</h1>
      </div>
      <div class="case__intro">
        <p class="case__summary">{{ project.summary }}</p>
        <div v-if="project.url || project.repo" class="case__links">
          <a v-if="project.url" :href="project.url" class="btn btn--primary" target="_blank" rel="noopener noreferrer">
            {{ text.visit }} ↗
          </a>
          <a v-if="project.repo" :href="project.repo" class="btn" :class="{ 'btn--primary': !project.url }" target="_blank" rel="noopener noreferrer">
            {{ text.repo }} ↗
          </a>
        </div>
        <ul class="case__tags" aria-label="Tags">
          <li v-for="tag in project.tags" :key="tag" class="tag">{{ tag }}</li>
        </ul>
      </div>
    </header>

    <ProjectShowcase :title="project.title" :screens="screens" :url="(project.url ?? project.repo)?.replace(/^https?:\/\//, '').replace(/\/$/, '')" />

    <div class="case__blocks">
      <section v-for="(block, i) in blocks" :key="block.title" class="card case__block">
        <div class="case__block-head">
          <span class="case__num" aria-hidden="true">0{{ i + 1 }}</span>
          <h2>{{ block.title }}</h2>
        </div>
        <p>{{ block.body }}</p>
      </section>
    </div>

    <NuxtLink v-if="next.slug !== project.slug" :to="`/work/${next.slug}`" class="card next">
      <span class="eyebrow">{{ text.next }}</span>
      <span class="next__title">{{ next.title }} →</span>
    </NuxtLink>
  </article>
</template>

<style scoped>
.case {
  --case-accent: var(--case-accent-base);
  display: grid;
  gap: clamp(40px, 6vw, 64px);
  padding-block: 32px 96px;
}

.back {
  justify-self: start;
  color: var(--muted);
  text-decoration: none;
}

.back:hover {
  color: var(--fg);
}

.case__header {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
  align-items: end;
  gap: 24px 48px;
  margin-top: -16px;
}

.case__title {
  margin-top: 8px;
  font-size: clamp(1.9rem, 4.6vw, 3.2rem);
  font-weight: 800;
  line-height: 1;
  color: var(--case-accent);
}

.case__intro {
  display: grid;
  gap: 16px;
}

.case__summary {
  color: var(--muted);
  font-size: 1.1rem;
}

.case__links {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.case__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 0;
  list-style: none;
}

.case__blocks {
  display: grid;
  gap: 16px;
}

/* Full-width cards: number + title on top, text underneath */
.case__block {
  display: grid;
  gap: 16px;
  padding: clamp(24px, 3vw, 36px);
}

.case__block-head {
  display: grid;
  align-content: start;
  gap: 8px;
}

.case__num {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--case-accent);
}

.case__block h2 {
  font-size: 1.25rem;
}

.case__block p {
  color: var(--muted);
  font-size: 1.05rem;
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

:global(:root[data-theme='light']) .case {
  --case-accent: color-mix(in srgb, var(--case-accent-base) 62%, #14162a);
}

@media (max-width: 819px) {
  .case__header {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
