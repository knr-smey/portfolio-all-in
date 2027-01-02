<script setup lang="ts">
// Lot size = money at risk ÷ (stop distance × units in one lot). Runs in the browser; nothing is sent.
import type { Fact } from './ChartFacts.vue'

const props = defineProps<{ stopDistance: number; unitsPerLot: number }>()
const { text: chartText } = useChartLanguage()
const text = computed(() => chartText.value.lots)

const account = ref<number | ''>(1000)
const risk = ref<number | ''>(1)

const facts = computed<Fact[]>(() => {
  const money = (Math.max(0, Number(account.value)) * Math.max(0, Number(risk.value))) / 100
  // Rounded down, so the risk is never more than chosen
  const lots = props.stopDistance ? Math.floor((money / (props.stopDistance * props.unitsPerLot)) * 100 + 1e-9) / 100 : 0
  return [
    { label: text.value.stop, value: `$${formatNumber(props.stopDistance)}` },
    { label: text.value.atRisk, value: `$${formatNumber(money)}` },
    { label: text.value.size, value: money > 0 && lots < 0.01 ? text.value.tooSmall : formatNumber(lots) },
  ]
})
</script>

<template>
  <ChartPanel :title="text.title">
    <slot />
    <div class="inputs">
      <div class="field">
        <label for="lot-account">{{ text.account }}</label>
        <input id="lot-account" v-model.number="account" type="number" min="0" step="100" inputmode="decimal" class="input" />
      </div>
      <div class="field">
        <label for="lot-risk">{{ text.risk }}</label>
        <input id="lot-risk" v-model.number="risk" type="number" min="0" max="100" step="0.5" inputmode="decimal" class="input" />
      </div>
    </div>
    <ChartFacts :facts="facts" />
    <p class="note">{{ text.note(unitsPerLot) }}</p>
  </ChartPanel>
</template>

<style scoped>
.inputs {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 126px), 1fr));
  align-items: end;
  gap: 12px;
}

.inputs :is(.field, input) {
  min-width: 0;
}

.inputs:lang(km) label {
  line-height: 1.7;
  font-size: 0.85rem;
}

.note {
  color: var(--muted);
  font-size: 0.8rem;
}
</style>
