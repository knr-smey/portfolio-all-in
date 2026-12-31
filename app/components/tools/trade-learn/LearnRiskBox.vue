<script setup lang="ts">
const { text } = useTradeLearn()
</script>

<template>
  <section class="card risk" aria-labelledby="risk-title">
    <h2 id="risk-title">{{ text.home.riskTitle }}</h2>
    <ul>
      <li v-for="line in text.home.risk" :key="line">{{ line }}</li>
    </ul>
  </section>
</template>

<style scoped>
.risk {
  display: grid;
  gap: 12px;
  padding: 24px;
  border-color: var(--warm);
}

h2 {
  color: var(--warm);
  font-size: 1.05rem;
}

ul {
  display: grid;
  gap: 6px;
  padding-left: 20px;
}
</style>
