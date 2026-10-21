<script setup lang="ts">
import type { Project } from '~/data/projects'
import { sections } from '~/data/site'

defineProps<{ project: Project }>()

const MAX_TILT = 10
const card = ref<HTMLElement | null>(null)
let enabled = false

onMounted(() => {
  enabled = hasFinePointer() && !prefersReducedMotion()
})

function onMove(e: PointerEvent) {
  if (!enabled || !card.value) return
  const rect = card.value.getBoundingClientRect()
  const px = (e.clientX - rect.left) / rect.width
  const py = (e.clientY - rect.top) / rect.height
  card.value.style.setProperty('--mx', `${px * 100}%`)
  card.value.style.setProperty('--my', `${py * 100}%`)
  card.value.style.setProperty('--ry', `${(px - 0.5) * 2 * MAX_TILT}deg`)
  card.value.style.setProperty('--rx', `${-(py - 0.5) * 2 * MAX_TILT}deg`)
}

function onLeave() {
  card.value?.style.setProperty('--rx', '0deg')
  card.value?.style.setProperty('--ry', '0deg')
}
</script>

<template>
  <article ref="card" class="card project" @pointermove="onMove" @pointerleave="onLeave">
    <NuxtLink :to="`/work/${project.slug}`" class="project__link">
      <div class="project__cover">
        <NuxtImg
          :src="project.cover"
          :style="project.coverPosition ? { objectPosition: project.coverPosition } : undefined"
          :alt="`${project.title} cover`"
          width="1200"
          sizes="xs:100vw md:50vw lg:560px"
          loading="lazy"
          decoding="async"
        />
      </div>
      <div class="project__body">
        <div class="project__head">
          <h3 class="project__title">{{ project.title }}</h3>
          <span class="project__year">{{ project.year }}</span>
        </div>
        <p class="project__summary">{{ project.summary }}</p>
        <ul class="project__tags" aria-label="Tags">
          <li v-for="tag in project.tags" :key="tag" class="tag">{{ tag }}</li>
        </ul>
        <span class="project__more">{{ sections.work.cardLink }} →</span>
      </div>
    </NuxtLink>
  </article>
</template>

<style scoped>
.project {
  --mx: 50%;
  --my: 50%;
  --rx: 0deg;
  --ry: 0deg;
  position: relative;
  overflow: hidden;
  transform: perspective(900px) rotateX(var(--rx)) rotateY(var(--ry));
  transition: transform 0.4s cubic-bezier(0.2, 0.8, 0.2, 1), border-color 0.3s;
  will-change: transform;
}

/* Soft light that follows the cursor */
.project::after {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(420px circle at var(--mx) var(--my), color-mix(in srgb, var(--accent) 14%, transparent), transparent 60%);
  opacity: 0;
  transition: opacity 0.3s;
  pointer-events: none;
}

.project:hover {
  border-color: color-mix(in srgb, var(--accent) 40%, transparent);
}

.project:hover::after {
  opacity: 1;
}

.project__link {
  display: block;
  height: 100%;
  text-decoration: none;
  border-radius: inherit;
}

.project__cover {
  aspect-ratio: 3 / 2;
  overflow: hidden;
  background: var(--surface-2);
}

.project__cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  /* Screenshots: keep the top-left (logo, sidebar, headline) and trim the far right if needed */
  object-position: left top;
  transition: transform 0.6s ease;
}

.project:hover .project__cover img {
  transform: scale(1.04);
}

.project__body {
  display: grid;
  gap: 12px;
  padding: 24px;
}

.project__head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 12px;
}

.project__title {
  font-size: 1.3rem;
}

.project__year {
  font-family: var(--font-mono);
  font-size: 0.85rem;
  color: var(--muted);
}

.project__summary {
  color: var(--muted);
}

.project__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 0;
  list-style: none;
}

.project__more {
  font-weight: 600;
  color: var(--accent);
}
</style>
