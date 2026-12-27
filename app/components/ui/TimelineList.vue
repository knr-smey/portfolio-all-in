<script setup lang="ts">
import type { TimelineEntry } from '#shared/utils/timeline'

defineProps<{ title: string; entries: TimelineEntry[]; headingId: string }>()
</script>

<template>
  <div v-if="entries.length" class="timeline">
    <h3 :id="headingId" class="timeline__title">{{ title }}</h3>
    <ol class="timeline__list" :aria-labelledby="headingId">
      <li v-for="(entry, i) in entries" :key="i" class="item" data-reveal>
        <p class="item__period">{{ entry.period }}</p>
        <div class="item__body">
          <h4 class="item__title">{{ entry.title }}</h4>
          <p class="item__place">{{ entry.place }}</p>
          <p v-if="entry.description" class="item__desc">{{ entry.description }}</p>
          <ul v-if="entry.highlights?.length" class="item__highlights">
            <li v-for="h in entry.highlights" :key="h">{{ h }}</li>
          </ul>
        </div>
      </li>
    </ol>
  </div>
</template>

<style scoped>
.timeline__title {
  margin-bottom: 16px;
  font-size: 1.1rem;
}

.timeline__list {
  padding: 0;
  border-top: 1px solid var(--line);
  list-style: none;
}

/* Period on the left, details on the right (stacked on phones), a line between entries */
.item {
  display: grid;
  gap: 8px;
  padding-block: 24px;
  border-bottom: 1px solid var(--line);
}

.item:last-child {
  border-bottom: 0;
}

.item__period {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.8rem;
}

.item__body {
  display: grid;
  gap: 2px;
}

.item__title {
  font-family: var(--font-body);
  font-size: 1.05rem;
  font-weight: 700;
  letter-spacing: 0;
}

.item__place {
  color: var(--muted);
  font-size: 0.95rem;
}

.item__desc {
  max-width: 65ch;
  margin-top: 8px;
  color: var(--muted);
}

.item__highlights {
  display: grid;
  gap: 4px;
  max-width: 65ch;
  margin-top: 8px;
  padding-left: 18px;
  color: var(--muted);
}

@media (min-width: 720px) {
  .item {
    grid-template-columns: 200px minmax(0, 1fr);
    gap: 24px;
  }

  .item__period {
    padding-top: 3px;
  }
}
</style>
