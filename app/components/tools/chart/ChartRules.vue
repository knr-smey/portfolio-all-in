<script setup lang="ts">
import { chartText as text } from '~/data/tools/chart'
</script>

<template>
  <ChartPanel :title="text.rulesTitle">
    <dl class="rules">
      <div v-for="rule in text.rules" :key="rule.title">
        <dt>{{ rule.title }}</dt>
        <dd>{{ rule.body }}</dd>
      </div>
    </dl>
    <NuxtLink to="/tools/trade-learn" class="text-link learn">{{ text.learnLink }} <span aria-hidden="true">→</span></NuxtLink>
  </ChartPanel>
</template>

<style scoped>
.learn {
  margin-top: 20px;
}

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
