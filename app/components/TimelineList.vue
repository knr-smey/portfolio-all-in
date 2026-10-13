<script setup lang="ts">
import type { TimelineEntry } from '~/data/about'

defineProps<{ title: string; entries: TimelineEntry[]; headingId: string }>()
</script>

<template>
  <div class="timeline">
    <h3 :id="headingId" class="timeline__title">{{ title }}</h3>
    <ol class="timeline__list" :aria-labelledby="headingId">
      <li v-for="entry in entries" :key="entry.period + entry.title" class="item" data-reveal>
        <span class="item__dot" aria-hidden="true" />
        <p class="item__period">{{ entry.period }}</p>
        <h4 class="item__title">{{ entry.title }}</h4>
        <p class="item__place">{{ entry.place }}</p>
        <p v-if="entry.description" class="item__desc">{{ entry.description }}</p>
        <ul v-if="entry.highlights?.length" class="item__highlights">
          <li v-for="h in entry.highlights" :key="h">{{ h }}</li>
        </ul>
      </li>
    </ol>
  </div>
</template>

<style scoped>
.timeline__title {
  margin-bottom: 20px;
  font-size: 1.2rem;
}

.timeline__list {
  position: relative;
  display: grid;
  gap: 28px;
  padding: 0 0 0 28px;
  list-style: none;
}

/* Vertical line */
.timeline__list::before {
  content: '';
  position: absolute;
  top: 6px;
  bottom: 6px;
  left: 5px;
  width: 1px;
  background: linear-gradient(to bottom, var(--accent), var(--violet), transparent);
}

.item {
  position: relative;
}

.item__dot {
  position: absolute;
  top: 6px;
  left: -28px;
  width: 11px;
  height: 11px;
  border-radius: 50%;
  background: var(--bg);
  border: 2px solid var(--accent);
  box-shadow: 0 0 10px color-mix(in srgb, var(--accent) 50%, transparent);
}

.item__period {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--accent);
}

.item__title {
  margin-top: 4px;
  font-size: 1.05rem;
}

.item__place {
  color: var(--muted);
  font-size: 0.95rem;
}

.item__desc {
  margin-top: 8px;
  color: var(--muted);
}

.item__highlights {
  display: grid;
  gap: 4px;
  margin-top: 8px;
  padding-left: 18px;
  color: var(--muted);
}

.item__highlights li::marker {
  color: var(--violet);
}
</style>
