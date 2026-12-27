<script setup lang="ts">
import { postTypes, type Post } from '~/data/share'

defineProps<{ post: Post }>()
</script>

<template>
  <article class="post">
    <p class="post__meta">
      <span class="post__type">{{ postTypes[post.type] }}</span>
      <time :datetime="post.date">{{ formatDate(post.date) }}</time>
    </p>
    <div class="post__body">
      <h2 class="post__title">
        <NuxtLink :to="`/share/${post.slug}`">{{ post.title }}</NuxtLink>
      </h2>
      <p class="muted">{{ post.summary }}</p>
    </div>
  </article>
</template>

<style scoped>
/* Same row as the projects list: details on the left, title and text on the right */
.post {
  position: relative;
  display: grid;
  gap: 10px;
  padding-block: 28px;
  border-bottom: 1px solid var(--line);
}

.post__meta {
  display: flex;
  gap: 12px;
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.8rem;
}

.post__type {
  color: var(--accent);
}

.post__body {
  display: grid;
  gap: 8px;
  max-width: 62ch;
}

.post__title {
  font-size: clamp(1.15rem, 2.4vw, 1.5rem);
}

.post__title a {
  text-decoration: none;
  transition: color 0.2s;
}

/* The whole row is clickable */
.post__title a::after {
  content: '';
  position: absolute;
  inset: 0;
}

.post:hover .post__title a {
  color: var(--accent);
}

@media (min-width: 820px) {
  .post {
    grid-template-columns: 200px minmax(0, 1fr);
    gap: 32px;
  }

  .post__meta {
    padding-top: 6px;
  }
}
</style>
