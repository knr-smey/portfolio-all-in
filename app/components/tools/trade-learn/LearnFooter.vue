<script setup lang="ts">
const { text } = useTradeLearn()
</script>

<template>
  <footer class="foot">
    <p class="container">{{ text.warning }}</p>
  </footer>
</template>

<style scoped>
.foot {
  padding-block: 20px calc(20px + env(safe-area-inset-bottom));
  border-top: 1px solid var(--line);
  color: var(--warm);
  font-size: 0.9rem;
}
</style>
