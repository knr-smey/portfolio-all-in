<script setup lang="ts">
// One grey shape of a loading placeholder, with a soft light moving across it.
withDefaults(defineProps<{ width?: string; height?: string; round?: boolean }>(), { width: '100%', height: '0.8em' })
</script>

<template>
  <span class="bar" :class="{ 'bar--round': round }" :style="{ width, height }" />
</template>

<style scoped>
.bar {
  display: block;
  flex: none;
  max-width: 100%;
  border-radius: 6px;
  background: linear-gradient(100deg, var(--line) 35%, color-mix(in srgb, var(--line) 75%, var(--muted)) 50%, var(--line) 65%) 100% 0 / 300% 100%;
  opacity: 0.7;
  animation: shine 1.6s linear infinite;
}

.bar--round {
  border-radius: var(--radius-pill);
}

@keyframes shine {
  to {
    background-position: 0 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .bar {
    background: var(--line);
    animation: none;
  }
}
</style>
