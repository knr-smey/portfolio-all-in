<script setup lang="ts">
// A table that scrolls sideways inside its card on phones.
defineProps<{ label: string; columns: string[] }>()
</script>

<template>
  <div class="scroll" role="region" :aria-label="label" tabindex="0">
    <table>
      <thead><tr><th v-for="column in columns" :key="column" scope="col">{{ column }}</th></tr></thead>
      <tbody><slot /></tbody>
    </table>
  </div>
</template>

<style scoped>
.scroll { overflow: auto; }
table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
th, :slotted(td) { text-align: left; padding: 12px 14px; border-bottom: 1px solid var(--line); white-space: nowrap; }
th { color: var(--muted); font-weight: 500; }
:slotted(.gain) { color: var(--success); }
:slotted(.loss) { color: var(--danger); }
</style>
