<script setup lang="ts">
import { site } from '~/data/site'
import { postTypes, sharePageText as text, sortedPosts, type PostType } from '~/data/share'

const active = ref<PostType | 'all'>('all')
const filters = [{ id: 'all' as const, label: text.all }, ...Object.entries(postTypes).map(([id, label]) => ({ id: id as PostType, label }))]
const visible = computed(() => sortedPosts.filter((p) => active.value === 'all' || p.type === active.value))

useSeoMeta({
  title: `${text.title} · ${site.name}`,
  description: text.intro,
  ogTitle: `${text.title} · ${site.name}`,
  ogDescription: text.intro,
})
</script>

<template>
  <section class="share">
    <header class="head">
      <h1 class="page-title">{{ text.title }}</h1>
      <p class="lead">{{ text.intro }}</p>
    </header>

    <div class="filters" role="group" :aria-label="text.filterLabel">
      <button
        v-for="filter in filters"
        :key="filter.id"
        type="button"
        class="btn btn--small"
        :class="{ 'btn--primary': active === filter.id }"
        :aria-pressed="active === filter.id"
        @click="active = filter.id"
      >
        {{ filter.label }}
      </button>
    </div>

    <div class="list">
      <PostRow v-for="post in visible" :key="post.slug" :post="post" />
    </div>
  </section>
</template>

<style scoped>
.share {
  padding-block: clamp(20px, 3vw, 32px) 112px;
}

.head {
  display: grid;
  gap: 16px;
  max-width: 640px;
  margin-bottom: clamp(32px, 5vw, 48px);
}

.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 24px;
}

.list {
  border-top: 1px solid var(--line);
}
</style>
