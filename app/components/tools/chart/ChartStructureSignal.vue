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
      <p>{{ tr('Waiting for the candle to close.', 'កំពុងរង់ចាំទៀនបិទ។') }}</p>
    </div>
    <template v-else-if="plan">
      <div>
        <b :class="plan.side === 'BUY' ? 'is-up' : 'is-down'">FVG {{ plan.side }}</b>
        <p>{{ plan.time === market.asOf ? tr('Retest confirmed at the last close.', 'ទៀនដែលទើបបិទបានបញ្ជាក់ Retest ហើយ។') : tr('Earlier retest. No new entry.', 'នេះជា Retest ពីមុន។ មិនមានចំណុចចូលថ្មីទេ។') }}</p>
        <p>{{ plan.side === 'BUY' ? tr('The candle entered the gap and closed above it.', 'ទៀនបានចូលក្នុងចន្លោះ FVG រួចបិទនៅខាងលើវិញ។') : tr('The candle entered the gap and closed below it.', 'ទៀនបានចូលក្នុងចន្លោះ FVG រួចបិទនៅខាងក្រោមវិញ។') }}</p>
      </div>
      <ChartFacts :facts="[
        { label: text.signal.entry, value: formatNumber(plan.entry) },
        { label: text.signal.stopLoss, value: formatNumber(plan.stop), color: 'is-down' },
        ...chartTargets(plan.entry, plan.target).map(t => ({
          label: t.name + tr(' · guide', ' · សម្រាប់មើល'), value: formatNumber(t.price), color: 'is-up',
        })),
        { label: tr('Final TP', 'TP ចុងក្រោយ') + ' · 2R', value: formatNumber(plan.target), color: 'is-up' },
      ]" />
    </template>
    <div v-else-if="gap">
      <b>{{ tr('WAIT', 'រង់ចាំ') }} · {{ gap.up ? tr('Bullish FVG', 'FVG ឡើង') : tr('Bearish FVG', 'FVG ចុះ') }}</b>
      <p>{{ formatNumber(gap.low) }} – {{ formatNumber(gap.high) }}</p>
      <p>{{ gap.up
        ? tr('Waiting for the first retest to close above the gap without touching its lower edge.', 'រង់ចាំតម្លៃត្រឡប់មក FVG លើកដំបូង រួចទៀនបិទនៅខាងលើវិញ ដោយមិនប៉ះគែមខាងក្រោម។')
        : tr('Waiting for the first retest to close below the gap without touching its upper edge.', 'រង់ចាំតម្លៃត្រឡប់មក FVG លើកដំបូង រួចទៀនបិទនៅខាងក្រោមវិញ ដោយមិនប៉ះគែមខាងលើ។') }}</p>
    </div>
    <p v-else>{{ tr('WAIT · No qualifying gap after a swing break.', 'រង់ចាំ · ក្រោយតម្លៃបំបែកកំពូល ឬបាត មិនទាន់មាន FVG ត្រូវតាមលក្ខខណ្ឌទេ។') }}</p>
    <details>
      <summary>{{ tr('Reading the chart', 'របៀបមើលក្រាហ្វ') }}</summary>
      <p><b>BOS</b> · {{ tr('Close beyond a swing high or low.', 'ទៀនបិទលើកំពូលមុន ឬក្រោមបាតមុន។') }}</p>
      <p><b>CHoCH</b> · {{ tr('Break against the previous direction.', 'តម្លៃបំបែកទៅទិសផ្ទុយពីមុន។') }}</p>
      <p><b>MSS</b> · {{ tr('Direction change after a liquidity sweep.', 'តម្លៃប្ដូរទិស ក្រោយ Liquidity sweep។') }}</p>
      <p><b>FVG</b> · {{ tr('Fair value gap between the first and third candles.', 'ចន្លោះតម្លៃដែលនៅទំនេររវាងទៀនទី 1 និងទី 3។') }}</p>
    </details>
  </ChartPanel>
</template>

<style scoped>
summary { cursor: pointer; color: var(--accent); font-size: .85rem; }
p { color: var(--muted); font-size: .9rem; line-height: 1.65; }
</style>
