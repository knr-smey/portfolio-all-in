<script setup lang="ts">
import type { MarketStructure } from '~/types/chart'
import { chartText } from '~/data/tools/chart'

const props = defineProps<{ market: MarketStructure; touch?: 'SL' | 'TP'; closed: string; unitsPerLot: number }>()
const plan = computed(() => props.market.plan)
const gap = computed(() => props.market.gap)
const text = chartText.signal
</script>

<template>
  <div class="grid">
    <ChartPanel title="Market structure" :note="'Last close · ' + closed">
      <div v-if="touch" role="status">
        <b :class="touch === 'SL' ? 'is-down' : 'is-up'">{{ text.touched[touch] }}</b>
        <p>Waiting for the candle to close.</p>
      </div>
      <template v-else-if="plan">
        <div>
          <b :class="plan.side === 'BUY' ? 'is-up' : 'is-down'">FVG {{ plan.side }}</b>
          <p>{{ plan.time === market.asOf ? 'Retest confirmed at the last close.' : 'Earlier retest. No new entry.' }}</p>
          <p>The candle entered the gap and closed {{ plan.side === 'BUY' ? 'above' : 'below' }} it.</p>
        </div>
        <ChartFacts :facts="[
          { label: 'Entry close', value: formatNumber(plan.entry) },
          { label: 'Stop', value: formatNumber(plan.stop), color: 'is-down' },
          { label: 'Target · 2R', value: formatNumber(plan.target), color: 'is-up' },
        ]" />
      </template>
      <div v-else-if="gap">
        <b>WAIT · {{ gap.up ? 'Bullish' : 'Bearish' }} FVG</b>
        <p>{{ formatNumber(gap.low) }} – {{ formatNumber(gap.high) }}</p>
        <p>Watching for the first retest to close {{ gap.up ? 'above' : 'below' }} the gap without touching its far edge.</p>
      </div>
      <p v-else>WAIT · No qualifying gap after a swing break.</p>
    </ChartPanel>
    <ChartLotSize v-if="plan && !touch" :stop-distance="Math.abs(plan.entry - plan.stop)" :units-per-lot="unitsPerLot" />
    <ChartPanel title="Reading the chart">
      <p><b>BOS</b> · Close beyond a swing high or low.</p>
      <p><b>CHoCH</b> · Break against the previous direction.</p>
      <p><b>MSS</b> · Direction change after a liquidity sweep.</p>
      <p><b>FVG</b> · Fair value gap between the first and third candles.</p>
      <p>Switch off Market structure for EMA trades.</p>
    </ChartPanel>
  </div>
</template>

<style scoped>
.grid { display: grid; gap: 16px; }
p { color: var(--muted); font-size: .9rem; line-height: 1.5; }
</style>
