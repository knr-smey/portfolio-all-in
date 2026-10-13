<script setup lang="ts">
import type { NuxtError } from '#app'
import { errorText as text } from '~/data/site'

const props = defineProps<{ error: NuxtError }>()
const notFound = computed(() => props.error.statusCode === 404)

useSeoMeta({ title: () => `${notFound.value ? text.notFoundTitle : text.genericTitle} · Rak Smey`, robots: 'noindex' })
</script>

<template>
  <NuxtLayout>
    <section class="error">
      <p class="eyebrow">{{ error.statusCode }}</p>
      <h1 class="error__title">{{ notFound ? text.notFoundTitle : text.genericTitle }}</h1>
      <p class="error__body">{{ notFound ? text.notFoundBody : error.statusMessage }}</p>
      <button type="button" class="btn btn--primary" @click="clearError({ redirect: '/' })">{{ text.home }}</button>
    </section>
  </NuxtLayout>
</template>

<style scoped>
.error {
  display: grid;
  justify-items: start;
  gap: 16px;
  padding-block: 120px;
}

.error__title {
  font-size: clamp(2rem, 7vw, 4rem);
  font-weight: 800;
}

.error__body {
  color: var(--muted);
}
</style>
