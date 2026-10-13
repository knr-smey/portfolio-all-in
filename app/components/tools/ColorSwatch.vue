<script setup lang="ts">
import { paletteText as text } from '~/data/toolText'

const props = defineProps<{ color: string; locked: boolean }>()
const emit = defineEmits<{ copy: []; toggleLock: [] }>()

const fg = computed(() => readableTextColor(props.color))
</script>

<template>
  <div class="swatch" :style="{ background: color, color: fg }">
    <button type="button" class="swatch__copy" :aria-label="text.copyHex(color)" @click="emit('copy')">
      <span class="swatch__hex">{{ color }}</span>
    </button>
    <button
      type="button"
      class="swatch__lock"
      :aria-pressed="locked"
      :aria-label="locked ? text.unlock : text.lock"
      :title="locked ? text.unlock : text.lock"
      @click="emit('toggleLock')"
    >
      <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
        <rect x="5" y="11" width="14" height="10" rx="2" />
        <path v-if="locked" d="M8 11V7a4 4 0 0 1 8 0v4" />
        <path v-else d="M8 11V7a4 4 0 0 1 7.5-2" />
      </svg>
    </button>
  </div>
</template>

<style scoped>
.swatch {
  position: relative;
  min-height: 220px;
  border-radius: 14px;
  overflow: hidden;
}

.swatch__copy {
  display: flex;
  align-items: flex-end;
  width: 100%;
  height: 100%;
  min-height: inherit;
  padding: 16px;
  border: 0;
  background: transparent;
  text-align: left;
}

.swatch__copy:focus-visible,
.swatch__lock:focus-visible {
  outline-color: currentColor;
  outline-offset: -4px;
}

.swatch__hex {
  font-family: var(--font-mono);
  font-weight: 500;
  text-transform: uppercase;
}

.swatch__lock {
  position: absolute;
  top: 10px;
  right: 10px;
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border: 0;
  border-radius: 50%;
  background: rgb(255 255 255 / 0.15);
  opacity: 0.7;
}

.swatch__lock[aria-pressed='true'] {
  opacity: 1;
  background: rgb(0 0 0 / 0.2);
}

@media (max-width: 819px) {
  .swatch {
    min-height: 72px;
  }
}
</style>
