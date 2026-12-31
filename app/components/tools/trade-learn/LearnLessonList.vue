<script setup lang="ts">
import type { Lesson } from '~/data/tools/trade-learn/types'

defineProps<{ lessons: Lesson[] }>()
const { text } = useTradeLearn()
</script>

<template>
  <ol class="list">
    <li v-for="(lesson, i) in lessons" :key="lesson.slug">
      <NuxtLink :to="`/tools/trade-learn/lessons/${lesson.slug}`" class="row">
        <span class="row__num" aria-hidden="true">{{ String(i + 1).padStart(2, '0') }}</span>
        <span class="row__text">
          <span class="row__title">{{ lesson.title }}</span>
          <span class="muted">{{ lesson.summary }}</span>
        </span>
        <span class="row__time">{{ text.lessons.minutes(lesson.minutes) }}</span>
      </NuxtLink>
    </li>
  </ol>
</template>

<style scoped>
.list {
  padding: 0;
  border-top: 1px solid var(--line);
  list-style: none;
}

.row {
  display: grid;
  grid-template-columns: auto 1fr auto;
  gap: 16px;
  padding-block: 18px;
  border-bottom: 1px solid var(--line);
  text-decoration: none;
}

.row__num,
.row__time {
  padding-top: 3px;
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.78rem;
}

.row__num {
  color: var(--accent);
}

.row__text {
  display: grid;
  gap: 2px;
}

.row__title {
  font-weight: 700;
}

.row:hover .row__title {
  color: var(--accent);
}
</style>
