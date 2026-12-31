<script setup lang="ts">
// Price now, change over 24 hours, and whether the price is live.
import type { ChartData } from '~/types/chart'
import { chartText as text } from '~/data/tools/chart'

const props = defineProps<{ data: ChartData | null; price: number | null; status: { label: string; color: string }; loading: boolean }>()

const change = computed(() => (props.data && props.price != null ? props.price - props.data.ref_price : null))
const percent = computed(() => (change.value != null ? (change.value / props.data!.ref_price) * 100 : null))
</script>

<template>
  <div class="quote">
    <p class="quote__price">
      <span v-if="price == null && loading" class="quote__bar" aria-hidden="true" />
      <template v-else>{{ price == null ? '—' : `$${formatNumber(price)}` }}</template>
    </p>
    <p v-if="change != null" class="quote__change" :class="gainClass(change)">
      {{ formatSigned(change) }} ({{ formatSigned(percent) }}%) <span class="muted">{{ text.day }}</span>
    </p>
    <p v-else-if="price == null && loading" class="quote__change" aria-hidden="true"><span class="quote__bar quote__bar--change" /></p>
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
  font-size: 1.25rem;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.quote__bar {
  display: inline-block;
  width: 6.6em;
  height: 0.8em;
  border-radius: 4px;
  background: var(--line);
  opacity: 0.7;
}

.quote__bar--change {
  width: 23ch;
}

.quote__change {
  font-family: var(--font-mono);
  font-size: 0.85rem;
}

.quote__status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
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
