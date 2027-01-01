<script setup lang="ts">
// Strong sell … strong buy meter, from 15 indicators, with each indicator's vote.
import type { ChartAnalysis } from '~/types/chart'

const props = defineProps<{ rating: NonNullable<ChartAnalysis['rating']> }>()
const { text: chartText, word } = useChartLanguage()
const text = computed(() => chartText.value.analysis)

const groups = computed(() => [
  { name: text.value.averages, ...props.rating.averages },
  { name: text.value.oscillators, ...props.rating.oscillators },
])
const voteClass = (action: string) => ({ BUY: 'is-up', SELL: 'is-down' })[action] ?? 'muted'
</script>

<template>
  <ChartPanel :title="text.rating">
    <div>
      <p class="label" :class="gainClass(rating.label === 'NEUTRAL' ? 0 : rating.score)">{{ word(rating.label) }}</p>
      <div class="meter" role="img" :aria-label="text.meter(word(rating.label))">
        <span class="meter__mark" :style="{ left: `${((rating.score + 1) / 2) * 100}%` }" />
      </div>
      <p class="votes">
        <span class="is-down">{{ text.votes.sell }} {{ rating.sell }}</span>
        <span class="muted">{{ text.votes.neutral }} {{ rating.neutral }}</span>
        <span class="is-up">{{ text.votes.buy }} {{ rating.buy }}</span>
      </p>
    </div>
    <div class="groups">
      <div v-for="group in groups" :key="group.name">
        <h3 class="eyebrow">{{ group.name }}</h3>
        <ul>
          <li v-for="item in group.items" :key="item.name">
            <span>{{ item.name }}</span>
            <span :class="voteClass(item.action)">{{ word(item.action) }}</span>
          </li>
        </ul>
      </div>
    </div>
  </ChartPanel>
</template>

<style scoped>
.label {
  font-size: 1.1rem;
  font-weight: 700;
}

.meter {
  position: relative;
  height: 8px;
  margin-block: 12px;
  border-radius: var(--radius-pill);
  background: linear-gradient(90deg, var(--danger), var(--line) 50%, var(--success));
}

.meter__mark {
  position: absolute;
  top: -4px;
  width: 4px;
  height: 16px;
  margin-left: -2px;
  border-radius: 2px;
  background: var(--fg);
}

.votes {
  display: flex;
  justify-content: space-between;
  font-size: 0.85rem;
}

.groups {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 20px;
}

ul {
  display: grid;
  gap: 6px;
  margin-top: 10px;
  padding: 0;
  list-style: none;
  font-size: 0.82rem;
}

li {
  display: flex;
  justify-content: space-between;
  gap: 8px;
}
</style>
