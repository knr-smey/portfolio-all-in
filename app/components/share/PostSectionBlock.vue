<script setup lang="ts">
import type { PostSection } from '~/data/share'

defineProps<{ section: PostSection; /** Step number, for roadmaps */ step?: number }>()
</script>

<template>
  <section class="block">
    <h2 class="block__title">
      <span v-if="step" class="block__num">{{ String(step).padStart(2, '0') }}</span>
      {{ section.title }}
    </h2>
    <div class="block__body">
      <img v-if="section.image" :src="section.image.url" :alt="section.image.alt" />
      <p>{{ section.body }}</p>
      <ul v-if="section.points?.length" class="block__points">
        <li v-for="point in section.points" :key="point">{{ point }}</li>
      </ul>
      <p v-for="link in section.links" :key="link.href">
        <a :href="link.href" class="text-link" target="_blank" rel="noopener noreferrer">
          {{ link.label }} <span aria-hidden="true">↗</span>
        </a>
      </p>
    </div>
  </section>
</template>

<style scoped>
.block {
  display: grid;
  gap: 12px;
  padding-block: clamp(28px, 4vw, 40px);
  border-bottom: 1px solid var(--line);
}

.block__title {
  display: flex;
  align-items: baseline;
  gap: 12px;
  font-size: 1.1rem;
}

.block__num {
  color: var(--accent);
  font-family: var(--font-mono);
  font-size: 0.78rem;
  font-weight: 400;
}

.block__body {
  display: grid;
  gap: 12px;
  max-width: 65ch;
  color: var(--muted);
}

.block__points {
  display: grid;
  gap: 4px;
  padding-left: 18px;
}

@media (min-width: 820px) {
  .block {
    grid-template-columns: 280px minmax(0, 1fr);
    gap: 24px;
  }
}
</style>
