<script setup lang="ts">
import { findPost, postTypes, sharePageText as text } from '~/data/share'

const route = useRoute()
const found = findPost(String(route.params.slug))

if (!found) {
  throw createError({ statusCode: 404, statusMessage: 'Post not found', fatal: true })
}

const post = found

useSeoMeta({
  title: `${post.title} · Rak Smey`,
  description: post.summary,
  ogType: 'article',
  ogTitle: post.title,
  ogDescription: post.summary,
})

const toast = useToast()
async function copyLink() {
  const ok = await copyText(window.location.href)
  toast.show(ok ? text.copied : text.copyFailed)
}
</script>

<template>
  <article class="post">
    <NuxtLink to="/share" class="back-link">{{ text.back }}</NuxtLink>

    <header class="head">
      <p class="eyebrow">{{ postTypes[post.type] }} · <time :datetime="post.date">{{ formatDate(post.date) }}</time></p>
      <h1 class="page-title">{{ post.title }}</h1>
      <p class="lead">{{ post.summary }}</p>
      <button type="button" class="btn btn--small" @click="copyLink">{{ text.copyLink }}</button>
    </header>

    <div class="sections">
      <PostSectionBlock
        v-for="(section, i) in post.sections"
        :key="section.title"
        :section="section"
        :step="post.type === 'roadmap' ? i + 1 : undefined"
      />
    </div>
  </article>
</template>

<style scoped>
.post {
  display: grid;
  gap: 40px;
  padding-block: 32px 112px;
}

.head {
  display: grid;
  justify-items: start;
  gap: 16px;
  max-width: 760px;
}

.sections {
  border-top: 1px solid var(--line);
}
</style>
