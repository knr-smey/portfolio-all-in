<script setup lang="ts">
// The answer of the calculator, with its warnings.
import type { LearnMarket } from '~/data/tools/trade-learn/markets'
import type { PlannedPosition } from '~/utils/positionSize'

const props = defineProps<{ position: PlannedPosition | null; market: LearnMarket; minimum: number; riskPercent: number }>()
const { text: all } = useTradeLearn()
const text = all.calculator

const money = (value: number) => `${formatNumber(value)} ${props.market.currency}`
const sizeDigits = computed(() => Math.max(0, Math.round(-Math.log10(props.market.quantityStep))))
const rows = computed(() => {
  const p = props.position
  return [
    { label: text.value, value: p ? money(p.value) : '—' },
    { label: text.loss, value: p ? money(p.loss) : '—' },
    { label: text.costs, value: p ? money(p.costs) : '—' },
  ]
})
</script>

<template>
  <section class="card result" aria-labelledby="position-title">
    <h2 id="position-title">{{ text.result }}</h2>
    <dl aria-live="polite">
      <div class="size">
        <dt>{{ text.size }}</dt>
        <dd>{{ position ? `${formatNumber(position.size, sizeDigits)} ${market.unit}` : '—' }}</dd>
      </div>
      <div v-for="row in rows" :key="row.label">
        <dt>{{ row.label }}</dt>
        <dd>{{ row.value }}</dd>
      </div>
    </dl>
    <div role="status" class="notes">
      <p v-if="position?.tooSmall" class="error">{{ text.tooSmall(money(position.value), money(minimum)) }}</p>
      <p v-if="position?.capped" class="warm">{{ text.capped }}</p>
      <p v-if="riskPercent > 2" class="warm">{{ text.highRisk }}</p>
    </div>
    <p class="muted">{{ text.extra(String(market.slippagePercent), String(market.spread)) }}</p>
  </section>
</template>

<style scoped>
.result {
  display: grid;
  gap: 16px;
  padding: 24px;
  font-size: 0.95rem;
}

h2 {
  font-size: 1.05rem;
}

dl {
  display: grid;
}

dl div {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 4px 16px;
  padding-block: 12px;
  border-top: 1px solid var(--line);
}

dt {
  color: var(--muted);
}

dd {
  font-family: var(--font-mono);
}

.size dd {
  font-size: 1.25rem;
  font-weight: 500;
}

.notes {
  display: grid;
  gap: 8px;
}

.notes:empty {
  display: none;
}

.warm {
  color: var(--warm);
}
</style>
