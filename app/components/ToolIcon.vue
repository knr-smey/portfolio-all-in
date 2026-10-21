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
    <template v-else-if="name === 'video'">
      <rect x="3" y="4" width="18" height="13" rx="3" />
      <path d="m10.5 8 4 2.5-4 2.5zM12 19v2M9 20l3 1.5 3-1.5" />
    </template>
    <template v-else-if="name === 'palette'">
      <path d="M12 3a9 9 0 1 0 0 18c1.1 0 1.8-.9 1.8-1.8 0-.5-.2-.9-.5-1.2-.3-.3-.5-.7-.5-1.2 0-1 .8-1.8 1.8-1.8H17a4 4 0 0 0 4-4c0-4.4-4-8-9-8Z" />
      <circle cx="7.5" cy="11" r="1.2" /><circle cx="10.5" cy="7" r="1.2" /><circle cx="15" cy="7.5" r="1.2" />
    </template>
    <template v-else-if="name === 'gradient'">
      <rect x="3" y="3" width="18" height="18" rx="4" />
      <path d="M3 15 21 9M3 10l9-3M12 21l9-6" />
    </template>
    <template v-else>
      <rect x="5" y="3" width="14" height="18" rx="3" />
      <path d="M8 7h8M8 11h2M12 11h2M16 11h0M8 15h2M12 15h2M8 18h8" />
    </template>
  </svg>
</template>
