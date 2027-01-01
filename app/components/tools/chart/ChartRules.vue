<script setup lang="ts">
const { text } = useChartLanguage()
</script>

<template>
  <ChartPanel :title="text.rulesTitle">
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
