<script setup lang="ts">
import { markets } from '~/data/tools/trade-learn/markets'

const { text } = useTradeLearn()
</script>

<template>
  <ul class="markets">
    <li v-for="market in markets" :key="market.id" class="card" :class="{ 'is-off': !market.enabled }">
      <span><strong>{{ market.name }}</strong> <span class="muted">{{ market.symbol }}</span></span>
      <span class="eyebrow">{{ market.enabled ? text.home.marketOn : text.soon }}</span>
    </li>
  </ul>
</template>

<style scoped>
.markets {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr));
  gap: 12px;
  padding: 0;
  list-style: none;
}

li {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 18px 20px;
}

.is-off {
  border-style: dashed;
  background: transparent;
}
</style>
