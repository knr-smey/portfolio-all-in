<script setup lang="ts">
// One group of bot settings, with the styles its fields share.
defineProps<{ title: string; intro: string }>()
</script>

<template>
  <section class="card section">
    <header>
      <h2>{{ title }}</h2>
      <p class="intro">{{ intro }}</p>
    </header>
    <slot />
  </section>
</template>

<style scoped>
.section { display: grid; grid-template-columns: minmax(0, 1fr); gap: 20px; padding: clamp(16px, 3vw, 24px); }
h2 { font-size: 1.1rem; }
.intro { margin-top: 4px; color: var(--muted); font-size: 0.9rem; }
:slotted(.help) { overflow-wrap: anywhere; color: var(--muted); font-size: 0.85rem; }
:slotted(.error) { font-size: 0.875rem; }
:slotted(.input[aria-invalid='true']) { border-color: var(--danger); }
:slotted(.pair) { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 200px), 1fr)); align-items: start; gap: 20px 16px; }
:slotted(.check) { display: flex; align-items: baseline; gap: 10px; padding-block: 4px; }
:slotted(.check input) { flex: none; accent-color: var(--accent); }
</style>
