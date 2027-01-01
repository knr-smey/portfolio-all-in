<script setup lang="ts">
import { chartTargets } from '~/utils/chartTargets'
import type { MarketStructure } from '~/types/chart'

const props = defineProps<{ market: MarketStructure; touch?: 'SL' | 'TP'; closed: string }>()
const plan = computed(() => props.market.plan)
const gap = computed(() => props.market.gap)
const { text, tr } = useChartLanguage()
</script>

<template>
  <ChartPanel :title="tr('Market structure', 'រចនាសម្ព័ន្ធទីផ្សារ')" :note="tr('Last close', 'ទៀនបិទចុងក្រោយ') + ' · ' + closed">
    <div v-if="touch" role="status">
      <b :class="touch === 'SL' ? 'is-down' : 'is-up'">{{ text.signal.touched[touch] }}</b>
      <p>{{ tr('Waiting for the candle to close.', 'រង់ចាំទៀនបិទ។') }}</p>
    </div>
    <template v-else-if="plan">
      <div>
        <b :class="plan.side === 'BUY' ? 'is-up' : 'is-down'">FVG {{ plan.side }}</b>
        <p>{{ plan.time === market.asOf ? tr('Retest confirmed at the last close.', 'ទៀនចុងក្រោយបានបញ្ជាក់ការសាកល្បងឡើងវិញ។') : tr('Earlier retest. No new entry.', 'សញ្ញាពីមុន។ មិនមានចំណុចចូលថ្មីទេ។') }}</p>
        <p>{{ plan.side === 'BUY' ? tr('The candle entered the gap and closed above it.', 'ទៀនបានចូលក្នុង FVG ហើយបិទនៅខាងលើ។') : tr('The candle entered the gap and closed below it.', 'ទៀនបានចូលក្នុង FVG ហើយបិទនៅខាងក្រោម។') }}</p>
      </div>
      <ChartFacts :facts="[
        { label: text.signal.entry, value: formatNumber(plan.entry) },
        { label: text.signal.stopLoss, value: formatNumber(plan.stop), color: 'is-down' },
        ...chartTargets(plan.entry, plan.target).map(t => ({
          label: t.name + tr(' · guide', ' · កម្រិតយោង'), value: formatNumber(t.price), color: 'is-up',
        })),
        { label: tr('Final TP', 'TP ចុងក្រោយ') + ' · 2R', value: formatNumber(plan.target), color: 'is-up' },
      ]" />
    </template>
    <div v-else-if="gap">
      <b>{{ tr('WAIT', 'រង់ចាំ') }} · {{ gap.up ? tr('Bullish FVG', 'FVG ឡើង') : tr('Bearish FVG', 'FVG ចុះ') }}</b>
      <p>{{ formatNumber(gap.low) }} – {{ formatNumber(gap.high) }}</p>
      <p>{{ gap.up
        ? tr('Waiting for the first retest to close above the gap without touching its lower edge.', 'រង់ចាំទៀនសាកល្បង FVG លើកដំបូង ហើយបិទនៅខាងលើ ដោយមិនប៉ះព្រំខាងក្រោម។')
        : tr('Waiting for the first retest to close below the gap without touching its upper edge.', 'រង់ចាំទៀនសាកល្បង FVG លើកដំបូង ហើយបិទនៅខាងក្រោម ដោយមិនប៉ះព្រំខាងលើ។') }}</p>
    </div>
    <p v-else>{{ tr('WAIT · No qualifying gap after a swing break.', 'រង់ចាំ · មិនទាន់មាន FVG ដែលបំពេញលក្ខខណ្ឌក្រោយការបំបែកកម្រិត។') }}</p>
    <details>
      <summary>{{ tr('Reading the chart', 'របៀបអានក្រាហ្វ') }}</summary>
      <p><b>BOS</b> · {{ tr('Close beyond a swing high or low.', 'ទៀនបិទលើសកំពូល ឬក្រោមបាតមុន។') }}</p>
      <p><b>CHoCH</b> · {{ tr('Break against the previous direction.', 'ការបំបែកកម្រិតផ្ទុយពីទិសដៅមុន។') }}</p>
      <p><b>MSS</b> · {{ tr('Direction change after a liquidity sweep.', 'ការប្ដូរទិសដៅក្រោយ Liquidity sweep។') }}</p>
      <p><b>FVG</b> · {{ tr('Fair value gap between the first and third candles.', 'ចន្លោះតម្លៃរវាងទៀនទីមួយ និងទីបី។') }}</p>
    </details>
  </ChartPanel>
</template>

<style scoped>
summary { cursor: pointer; color: var(--accent); font-size: .85rem; }
p { color: var(--muted); font-size: .9rem; line-height: 1.65; }
</style>
