<script setup lang="ts">
import { chartText as text } from '~/data/tools/chart'
</script>

<template>
  <ChartPanel :title="text.tabs.rules">
    <dl class="rules">
      <div v-for="rule in text.rules" :key="rule.title">
        <dt>{{ rule.title }}</dt>
        <dd>{{ rule.body }}</dd>
      </div>
    </dl>
  </ChartPanel>
</template>

<style scoped>
.rules {
  display: grid;
  gap: 16px;
  max-width: 680px;
  font-size: 0.95rem;
}

dt {
  font-weight: 700;
}

dd {
  color: var(--muted);
}
</style>
