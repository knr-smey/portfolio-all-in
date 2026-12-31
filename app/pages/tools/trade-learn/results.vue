<script setup lang="ts">
import { activeMarkets, findMarket, markets } from '~/data/tools/trade-learn/markets'
import { findBacktest } from '~/data/tools/trade-learn/results'

definePageMeta({ layout: 'learn' })
const { text: all } = useTradeLearn()
const text = all.results
useLearnSeo(text.title, text.intro)

const chosen = ref(activeMarkets[0]!.id)
const market = computed(() => findMarket(chosen.value)!)
const backtest = computed(() => findBacktest(chosen.value))
</script>

<template>
  <div class="results">
    <LearnHead :title="text.title" :intro="text.intro" />

    <div class="filters" role="group" :aria-label="text.filter">
      <button v-for="m in markets" :key="m.id" type="button" class="btn btn--small" :class="{ 'btn--primary': chosen === m.id }" :aria-pressed="chosen === m.id" @click="chosen = m.id">
        {{ m.name }}{{ m.enabled ? '' : ` · ${all.soon}` }}
      </button>
    </div>

    <p v-if="!market.enabled" class="card empty">{{ text.noSource(market.name) }}</p>
    <template v-else>
      <LearnPanel :title="text.strategyTitle">
        <ul class="rules">
          <li v-for="rule in text.strategy" :key="rule">{{ rule }}</li>
        </ul>
      </LearnPanel>
      <LearnLive :market="market" />
      <LearnBacktest v-if="backtest" :backtest="backtest" :market="market" />
    </template>
  </div>
</template>

<style scoped>
.results {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
}

.results > :first-child {
  margin-bottom: 8px;
}

.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.empty {
  padding: 24px;
}

.rules {
  display: grid;
  gap: 8px;
  max-width: 680px;
  padding-left: 20px;
}
</style>
