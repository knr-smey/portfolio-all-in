<script setup lang="ts">
// A simple table that scrolls sideways inside its own box on phones.
defineProps<{ title: string; columns: string[]; tall?: boolean }>()
</script>

<template>
  <section class="table">
    <h3>{{ title }}</h3>
    <div class="scroll" :class="{ 'scroll--tall': tall }" tabindex="0" role="region" :aria-label="title">
      <table>
        <thead>
          <tr><th v-for="column in columns" :key="column" scope="col">{{ column }}</th></tr>
        </thead>
        <tbody><slot /></tbody>
      </table>
    </div>
  </section>
</template>

<style scoped>
.table {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 12px;
}

h3 {
  font-size: 1rem;
}

.scroll {
  overflow: auto;
}

.scroll--tall {
  max-height: 420px;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.85rem;
  white-space: nowrap;
}

th {
  position: sticky;
  top: 0;
  background: var(--surface);
  color: var(--muted);
  font-weight: 500;
}

th,
:slotted(td) {
  padding: 9px 16px 9px 0;
  border-bottom: 1px solid var(--line);
  text-align: left;
}

:slotted(td) {
  font-family: var(--font-mono);
}

:slotted(.is-up) {
  color: var(--success);
}

:slotted(.is-down) {
  color: var(--danger);
}
</style>
