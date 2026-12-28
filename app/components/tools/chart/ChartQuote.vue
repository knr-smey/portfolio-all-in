<script setup lang="ts">
// Price now, change over 24 hours, and whether the price is live.
import type { ChartData, LivePrice } from '~/types/chart'
import { chartText as text } from '~/data/tools/chart'

const props = defineProps<{ data: ChartData | null; price: number | null; live: LivePrice | null; liveFailed: boolean }>()

const change = computed(() => (props.data && props.price != null ? props.price - props.data.ref_price : null))
const percent = computed(() => (change.value != null ? (change.value / props.data!.ref_price) * 100 : null))

const status = computed(() => {
  if (props.liveFailed) return { label: text.offline, color: 'is-down' }
  if (!props.live) return { label: text.connecting, color: '' }
  const minutes = props.live.delay_min
  if (minutes > 30) return { label: text.closed, color: 'is-warm' }
  return { label: minutes < 1 ? text.live : text.delayed(Math.round(minutes)), color: 'is-up' }
})
</script>

<template>
  <div class="quote">
    <p class="quote__price">{{ price == null ? '—' : `$${formatNumber(price)}` }}</p>
    <p v-if="change != null" class="quote__change" :class="gainClass(change)">
      {{ formatSigned(change) }} ({{ formatSigned(percent) }}%) <span class="muted">{{ text.day }}</span>
    </p>
    <p class="quote__status" :class="status.color">
      <span class="dot" aria-hidden="true" />{{ status.label }}
    </p>
  </div>
</template>

<style scoped>
.quote {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 4px 16px;
}

.quote__price {
  font-family: var(--font-display);
  font-size: clamp(1.4rem, 5vw, 1.9rem);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.quote__change {
  font-family: var(--font-mono);
  font-size: 0.85rem;
}

.quote__status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-left: auto;
  font-size: 0.85rem;
  font-weight: 600;
}

.dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
}
</style>
