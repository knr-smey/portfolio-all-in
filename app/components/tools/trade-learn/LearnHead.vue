<script setup lang="ts">
defineProps<{ title: string; intro: string }>()
</script>

<template>
  <header class="head">
    <h1 class="page-title">{{ title }}</h1>
    <p class="lead">{{ intro }}</p>
    <slot />
  </header>
</template>

<style scoped>
.head {
  display: grid;
  gap: 16px;
  max-width: 680px;
  margin-bottom: clamp(28px, 5vw, 44px);
}
</style>
