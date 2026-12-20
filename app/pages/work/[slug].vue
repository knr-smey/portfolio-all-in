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
    <NuxtLink to="/#work" class="back-link">{{ text.back }}</NuxtLink>

    <header class="case__header">
      <p class="eyebrow">{{ project.year }}</p>
      <h1 class="page-title">{{ project.title }}</h1>
      <p class="lead case__summary">{{ project.summary }}</p>
      <p class="case__tags"><span class="visually-hidden">{{ text.tags }}: </span>{{ project.tags.join(' · ') }}</p>
      <div v-if="project.url || project.repo" class="case__links">
        <a v-if="project.url" :href="project.url" class="btn btn--primary" target="_blank" rel="noopener noreferrer">
          {{ text.visit }} ↗
        </a>
        <a v-if="project.repo" :href="project.repo" class="btn" :class="{ 'btn--primary': !project.url }" target="_blank" rel="noopener noreferrer">
          {{ text.repo }} ↗
        </a>
      </div>
    </header>

    <ProjectShowcase :title="project.title" :screens="screens" />

    <div class="case__blocks">
      <section v-for="(block, i) in blocks" :key="block.title" class="case__block">
        <h2 class="case__block-title">
          <span class="case__num" aria-hidden="true">0{{ i + 1 }}</span>
          {{ block.title }}
        </h2>
        <p>{{ block.body }}</p>
      </section>
    </div>

    <NuxtLink v-if="next.slug !== project.slug" :to="`/work/${next.slug}`" class="next">
      <span class="eyebrow">{{ text.next }}</span>
      <span class="next__title">{{ next.title }} <span aria-hidden="true">→</span></span>
    </NuxtLink>
  </article>
</template>

<style scoped>
.case {
  --case-accent: var(--case-accent-base);
  display: grid;
  gap: clamp(48px, 8vw, 80px);
  padding-block: 32px 112px;
}

.case__header {
  display: grid;
  justify-items: start;
  gap: 16px;
  max-width: 760px;
  margin-top: -24px;
}

.case__summary {
  max-width: 60ch;
}

.case__tags {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.78rem;
}

.case__links {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 8px;
}

/* Challenge / Solution / Result: title on the left, text on the right, a line between */
.case__blocks {
  display: grid;
  border-top: 1px solid var(--line);
}

.case__block {
  display: grid;
  gap: 12px;
  padding-block: clamp(28px, 4vw, 40px);
  border-bottom: 1px solid var(--line);
}

.case__block-title {
  display: flex;
  align-items: baseline;
  gap: 12px;
  font-size: 1.1rem;
}

.case__num {
  font-family: var(--font-mono);
  font-size: 0.78rem;
  font-weight: 400;
  color: var(--case-accent);
}

.case__block p {
  max-width: 65ch;
  color: var(--muted);
  font-size: 1.05rem;
}

.next {
  display: grid;
  gap: 8px;
  text-decoration: none;
}

.next__title {
  font-family: var(--font-display);
  font-size: clamp(1.4rem, 4vw, 2rem);
  font-weight: 600;
  letter-spacing: -0.02em;
}

.next__title span {
  display: inline-block;
  transition: transform 0.2s;
}

.next:hover .next__title span {
  transform: translateX(4px);
}

:global(:root[data-theme='light']) .case {
  --case-accent: color-mix(in srgb, var(--case-accent-base) 62%, #14162a);
}

@media (min-width: 820px) {
  .case__block {
    grid-template-columns: 280px minmax(0, 1fr);
    gap: 24px;
  }
}
</style>
