<script setup lang="ts">
// Card with a small title, used by all chart tabs.
defineProps<{ title: string; note?: string }>()
</script>

<template>
  <section class="card panel">
    <header class="panel__head">
      <h2 class="panel__title">{{ title }}</h2>
      <p v-if="note" class="panel__note">{{ note }}</p>
    </header>
    <slot />
  </section>
</template>

<style scoped>
.panel {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  align-content: start;
  gap: 16px;
  min-width: 0;
  padding: 20px;
}

.panel__head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 4px 12px;
}

.panel__title {
  font-size: 0.95rem;
}

.panel__note {
  color: var(--muted);
  font-size: 0.8rem;
}
</style>
