<script setup lang="ts">
// List of "label … value" rows.
export interface Fact {
  label: string
  value: string
  color?: string // is-up, is-down or is-warm
}
defineProps<{ facts: Fact[] }>()
</script>

<template>
  <dl class="facts">
    <div v-for="fact in facts" :key="fact.label" class="fact">
      <dt>{{ fact.label }}</dt>
      <dd :class="fact.color">{{ fact.value }}</dd>
    </div>
  </dl>
</template>

<style scoped>
.facts {
  display: grid;
  gap: 10px;
}

.fact {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  font-size: 0.9rem;
}

dt {
  color: var(--muted);
}

dd {
  font-family: var(--font-mono);
  font-size: 0.85rem;
  font-variant-numeric: tabular-nums;
  text-align: right;
}
</style>
