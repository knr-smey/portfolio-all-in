<script setup lang="ts">
// One block of the Results page. The label says what kind of numbers these are.
defineProps<{ title: string; label?: string; intro?: string }>()
</script>

<template>
  <section class="card panel">
    <header>
      <p v-if="label" class="eyebrow">{{ label }}</p>
      <h2>{{ title }}</h2>
      <p v-if="intro" class="muted">{{ intro }}</p>
    </header>
    <slot />
  </section>
</template>

<style scoped>
.panel {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 28px;
  padding: clamp(20px, 4vw, 32px);
}

header {
  display: grid;
  gap: 6px;
  max-width: 680px;
}

h2 {
  font-size: 1.3rem;
}
</style>
