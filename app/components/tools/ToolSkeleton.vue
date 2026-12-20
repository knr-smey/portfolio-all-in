<script setup lang="ts">
// Placeholder shown while a tool's code is still downloading (slow connections only:
// see the delay in pages/tools/[slug].vue). Grey blocks in the rough shape of a tool.
import { toolsPageText as text } from '~/data/tools/page'
</script>

<template>
  <div class="skeleton" role="status" aria-live="polite">
    <span class="visually-hidden">{{ text.loadingTool }}</span>
    <span class="block block--chips" aria-hidden="true" />
    <span class="block block--main" aria-hidden="true" />
    <span class="row" aria-hidden="true">
      <span class="block block--button" />
      <span class="block block--button block--end" />
    </span>
  </div>
</template>

<style scoped>
.skeleton {
  display: grid;
  gap: 14px;
}

.block {
  display: block;
  border-radius: var(--radius-sm);
  background: var(--surface-2);
  animation: pulse 1.4s ease-in-out infinite;
}

.block--chips {
  width: min(420px, 80%);
  height: 28px;
  border-radius: var(--radius-pill);
}

.block--main {
  height: clamp(180px, 30vw, 280px);
  border-radius: var(--radius);
}

.row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}

.block--button {
  width: 150px;
  height: 38px;
  border-radius: var(--radius-pill);
}

.block--end {
  width: 120px;
}

@keyframes pulse {
  50% {
    opacity: 0.45;
  }
}
</style>
