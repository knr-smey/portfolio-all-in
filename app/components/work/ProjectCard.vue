<script setup lang="ts">
import type { Project } from '~/data/projects'
import { sections } from '~/data/site'

const props = defineProps<{ project: Project }>()

const caseStudy = computed(() => `/work/${props.project.slug}`)
// Live website first, otherwise the code on GitHub
const external = computed(() => props.project.url ?? props.project.repo)
const externalLabel = computed(() => (props.project.url ? sections.work.visitLink : sections.work.repoLink))
</script>

<template>
  <article class="project">
    <span class="project__year">{{ project.year }}</span>

    <div class="project__body">
      <h3 class="project__title">
        <NuxtLink :to="caseStudy">{{ project.title }}</NuxtLink>
      </h3>
      <p class="project__summary">{{ project.summary }}</p>
      <p class="project__tags">
        <span class="visually-hidden">{{ sections.work.tagsLabel }}: </span>{{ project.tags.join(' · ') }}
      </p>
    </div>

    <div class="project__actions">
      <NuxtLink
        :to="caseStudy"
        class="icon-link"
        :aria-label="`${sections.work.cardLink}: ${project.title}`"
        :title="sections.work.cardLink"
      >
        <!-- Eye: read the case study -->
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"
          stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z" />
          <circle cx="12" cy="12" r="3" />
        </svg>
      </NuxtLink>
      <a
        v-if="external"
        :href="external"
        target="_blank"
        rel="noopener noreferrer"
        class="icon-link"
        :aria-label="`${externalLabel}: ${project.title}`"
        :title="externalLabel"
      >
        <!-- Arrow out of a box: open the live site -->
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"
          stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M14 4h6v6M20 4l-9 9" />
          <path d="M19 14v4a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h4" />
        </svg>
      </a>
    </div>
  </article>
</template>

<style scoped>
/* One row: year · title and text · icon links (stacked on phones), a line between rows */
.project {
  display: grid;
  gap: 10px;
  padding-block: 28px;
  border-bottom: 1px solid var(--line);
}

/* The next section's top line closes the list, so the last row needs none */
.project:last-child {
  border-bottom: 0;
}

.project__year {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.8rem;
}

.project__body {
  display: grid;
  gap: 8px;
  max-width: 62ch;
}

.project__title {
  font-size: clamp(1.15rem, 2.4vw, 1.5rem);
}

.project__title a {
  text-decoration: none;
  transition: color 0.2s;
}

.project__title a:hover {
  color: var(--accent);
}

.project__summary {
  color: var(--muted);
}

.project__tags {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

.project__actions {
  display: flex;
  gap: 8px;
  margin-top: 6px;
}

.icon-link {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border: 1px solid var(--line);
  border-radius: 50%;
  color: var(--muted);
  transition: color 0.2s, border-color 0.2s;
}

.icon-link:hover {
  color: var(--fg);
  border-color: var(--muted);
}

@media (min-width: 820px) {
  .project {
    grid-template-columns: 120px minmax(0, 1fr) auto;
    align-items: start;
    gap: 32px;
    padding-block: 36px;
  }

  .project__year {
    padding-top: 6px;
  }

  .project__actions {
    margin-top: 0;
  }
}
</style>
