<script setup lang="ts">
import type { ChartView } from '~/data/tools/chart'

defineProps<{ name: ChartView | 'back' | 'learn' }>()

const paths: Record<ChartView | 'back' | 'learn', string> = {
  chart: 'M7 4v4M7 16v4M17 4v2M17 14v6M5 8h4v8H5zM15 6h4v8h-4z',
  analysis: 'M18 11a7 7 0 1 1-14 0 7 7 0 0 1 14 0ZM20 20l-4-4M8 13l2-2 2 1.5L14.5 9',
  backtest: 'M3 3v18h18M7 14l4-4 4 4 5-6',
  rules: 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM12 11v5M12 8v.01',
  learn: 'M12 7c-2-1.6-4.700-2.200-8-2v13c3.300-.2 6 .4 8 2 2-1.600 4.700-2.200 8-2V5c-3.300-.2-6 .4-8 2zM12 7v13',
  back: 'M19 12H5M11 18l-6-6 6-6',
}
</script>

<template>
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8"
    stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path :d="paths[name]" />
  </svg>
</template>
