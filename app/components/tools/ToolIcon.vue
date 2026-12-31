<script setup lang="ts">
import type { ToolIconName } from '~/data/tools'

defineProps<{ name: ToolIconName }>()
</script>

<template>
  <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.6"
    stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <template v-if="name === 'removebg'">
      <path d="M4 7V5a1 1 0 0 1 1-1h2M17 4h2a1 1 0 0 1 1 1v2M20 17v2a1 1 0 0 1-1 1h-2M7 20H5a1 1 0 0 1-1-1v-2" />
      <circle cx="12" cy="9.5" r="2.5" />
      <path d="M7.5 17a4.5 4.5 0 0 1 9 0" />
    </template>
    <template v-else-if="name === 'subtitle'">
      <rect x="3" y="5" width="18" height="14" rx="3" />
      <path d="M7 14h4M13 14h4M7 10.5h10" />
    </template>
    <template v-else-if="name === 'chart'">
      <path d="M7 4v3M7 16v4M17 4v2M17 14v5" />
      <rect x="4.5" y="7" width="5" height="9" rx="1.2" />
      <rect x="14.5" y="6" width="5" height="8" rx="1.2" />
    </template>
    <template v-else-if="name === 'learn'">
      <path d="M12 7c-2-1.6-4.700-2.200-8-2v13c3.300-.2 6 .4 8 2 2-1.600 4.700-2.200 8-2V5c-3.300-.2-6 .4-8 2zM12 7v13" />
    </template>
    <template v-else>
      <rect x="3" y="4" width="18" height="13" rx="3" />
      <path d="m10.5 8 4 2.5-4 2.5zM12 19v2M9 20l3 1.5 3-1.5" />
    </template>
  </svg>
</template>
