<script setup lang="ts">
import { activeMarkets, findMarket, markets } from '~/data/tools/trade-learn/markets'
import { positionErrors, positionSize, type PositionField } from '~/utils/positionSize'

const { text: all } = useTradeLearn()
const text = all.calculator

const marketId = ref(activeMarkets[0]!.id)
const market = computed(() => findMarket(marketId.value)!)

// Example numbers. An emptied field gives '', which counts as "not filled in".
const form = reactive<Record<PositionField, number | string>>({ balance: 1000, risk: 1, entry: 50000, stop: 48000, fee: 0, minimum: 0 })
watch(market, (m) => {
  form.fee = m.feePercent ?? 0
  form.minimum = m.minimumOrder ?? 0
}, { immediate: true })

const number = (field: PositionField) => (form[field] === '' ? NaN : Number(form[field]))
const input = computed(() => ({
  balance: number('balance'), riskPercent: number('risk'), entry: number('entry'), stop: number('stop'),
  feePercent: number('fee'), minimumOrder: number('minimum'),
  slippagePercent: market.value.slippagePercent ?? 0, spread: market.value.spread ?? 0,
  contractSize: market.value.contractSize, quantityStep: market.value.quantityStep,
}))
const errors = computed(() => Object.fromEntries(positionErrors(input.value).map((f) => [f, text.errors[f]])) as Partial<Record<PositionField, string>>)
const position = computed(() => (Object.keys(errors.value).length ? null : positionSize(input.value)))
</script>

<template>
  <div class="calculator">
    <form class="card form" @submit.prevent>
      <div class="field wide">
        <label for="calc-market">{{ text.market }}</label>
        <select id="calc-market" v-model="marketId" class="input">
          <option v-for="m in markets" :key="m.id" :value="m.id" :disabled="!m.enabled">
            {{ m.name }} ({{ m.symbol }}){{ m.enabled ? '' : ` · ${all.soon}` }}
          </option>
        </select>
      </div>
      <LearnNumberField id="calc-balance" v-model="form.balance" :label="text.balance(market.currency)" :error="errors.balance" />
      <LearnNumberField id="calc-risk" v-model="form.risk" :label="text.risk" :error="errors.risk" />
      <LearnNumberField id="calc-entry" v-model="form.entry" :label="text.entry" :error="errors.entry" />
      <LearnNumberField id="calc-stop" v-model="form.stop" :label="text.stop" :error="errors.stop" />
      <LearnNumberField id="calc-fee" v-model="form.fee" :label="text.fee" :error="errors.fee" />
      <LearnNumberField id="calc-minimum" v-model="form.minimum" :label="text.minimum(market.currency)" :help="text.minimumHelp" :error="errors.minimum" />
      <p class="wide muted note">{{ text.example }}</p>
    </form>
    <LearnPosition :position="position" :market="market" :minimum="input.minimumOrder" :risk-percent="input.riskPercent" />
  </div>
</template>

<style scoped>
.calculator {
  display: grid;
  gap: 16px;
}

.form {
  display: grid;
  gap: 20px;
  padding: 24px;
}

.note {
  font-size: 0.9rem;
}

@media (min-width: 560px) {
  .form {
    grid-template-columns: 1fr 1fr;
  }

  .wide {
    grid-column: 1 / -1;
  }
}

@media (min-width: 900px) {
  .calculator {
    grid-template-columns: 1.4fr 1fr;
    align-items: start;
  }
}
</style>
