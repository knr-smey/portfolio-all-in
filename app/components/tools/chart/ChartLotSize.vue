<script setup lang="ts">
// Lot size = money at risk ÷ ((stop distance + estimated costs) × units in one lot). Runs in the browser; nothing is sent.
import type { Fact } from './ChartFacts.vue'

const props = defineProps<{ stopDistance: number; unitsPerLot: number; btcCost?: number | null }>()
const { text: chartText, tr } = useChartLanguage()
const text = computed(() => chartText.value.lots)

const account = ref<number | ''>(1000)
const risk = ref<number | ''>(1)
const profile = ref('generic')
const spread = ref<number | ''>('')
const exness = computed(() => props.btcCost != null && profile.value !== 'generic')
const contract = computed(() => exness.value && profile.value === 'cent' ? 0.01 : props.unitsPerLot)

const facts = computed<Fact[]>(() => {
  const money = (Math.max(0, Number(account.value)) * Math.max(0, Number(risk.value))) / 100
  // Rounded down, so the risk is never more than chosen
  const btc = props.btcCost != null
  const scale = btc && !exness.value ? 1_000_000 : 100
  const cost = exness.value && Number(spread.value) > 0 ? Number(spread.value) : props.btcCost ?? 0
  const perLot = (props.stopDistance + cost) * contract.value
  const lots = props.stopDistance ? Math.min(exness.value ? 200 : Infinity, Math.floor(money / perLot * scale) / scale) : 0
  return [
    { label: text.value.stop, value: `$${formatNumber(props.stopDistance)}` },
    ...(btc ? [{ label: tr('Est. round-trip cost / BTC', 'ថ្លៃចូលនិងចេញប៉ាន់ស្មាន / BTC'), value: '$' + formatNumber(cost) }] : []),
    { label: text.value.atRisk, value: '$' + formatNumber(btc ? lots * perLot : money) },
    { label: text.value.size, value: money > 0 && !lots ? (btc && !exness.value ? '< 0.000001 BTC' : text.value.tooSmall) : formatNumber(lots, btc && !exness.value ? 6 : 2) },
  ]
})
</script>

<template>
  <ChartPanel :title="text.title">
    <slot />
    <template v-if="btcCost != null">
      <select v-model="profile" class="input" :aria-label="tr('Account type', 'ប្រភេទគណនី')" @change="spread = ''">
        <option value="generic">BTC · {{ tr('Default', 'លំនាំដើម') }}</option>
        <option value="standard">Exness Standard · BTCUSD</option>
        <option value="cent">Exness Cent · BTCUSDc (MT5)</option>
      </select>
      <div v-if="exness" class="field">
        <label for="lot-spread">Ask − Bid (USD / BTC)</label>
        <input id="lot-spread" v-model.number="spread" class="input" type="number" min="0.0001" step="0.0001" :placeholder="String(btcCost)" />
        <small class="note">{{ tr('Blank uses the server estimate. Balance in USD.', 'ទុកចន្លោះទំនេរដើម្បីប្រើតម្លៃប៉ាន់ស្មាន។ ទុនគិតជា USD។') }}
          <template v-if="profile === 'cent'">1,000 USC = $10</template>
        </small>
      </div>
    </template>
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
    <p class="note">{{ exness ? '1 lot = ' + contract + ' BTC · 0.01–200 lots' : text.note(unitsPerLot) }}</p>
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
