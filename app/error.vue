<script setup lang="ts">
import type { NuxtError } from '#app'
import { errorText as text, notFoundCode } from '~/data/site'

const props = defineProps<{ error: NuxtError }>()
const notFound = computed(() => props.error.statusCode === 404)
const route = useRoute()

useSeoMeta({ title: () => `${notFound.value ? text.notFoundTitle : text.genericTitle} · Rak Smey`, robots: 'noindex' })
</script>

<template>
  <NuxtLayout>
    <section class="error-page">
      <p class="eyebrow">{{ error.statusCode }}</p>
      <h1 class="page-title">{{ notFound ? text.notFoundTitle : text.genericTitle }}</h1>
      <p class="lead">{{ notFound ? text.notFoundBody : error.statusMessage }}</p>
      <!-- Decorative: the title and text above already say the same thing -->
      <CodeWindow
        v-if="notFound"
        class="code-window"
        aria-hidden="true"
        :file="notFoundCode.file"
        :lines="notFoundCode.lines(route.path)"
        :command="notFoundCode.command"
        :output="notFoundCode.output"
      />
      <button type="button" class="btn btn--primary" @click="clearError({ redirect: '/' })">{{ text.home }}</button>
    </section>
  </NuxtLayout>
</template>

<style scoped>
.error-page {
  display: grid;
  grid-template-columns: minmax(0, 720px);
  justify-items: start;
  gap: 16px;
  padding-block: clamp(24px, 4vw, 40px) clamp(48px, 7vw, 80px);
}

.code-window {
  margin-top: 8px;
}

.error-page .btn {
  margin-top: 8px;
}
</style>
