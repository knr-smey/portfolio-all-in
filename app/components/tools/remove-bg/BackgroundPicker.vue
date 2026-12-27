<script setup lang="ts">
// Background behind the cut-out: transparent, white, black or a custom colour.
import { removeBgText as text } from '~/data/tools/removeBg'

export type Background = keyof typeof text.backgrounds

const background = defineModel<Background>({ required: true })
const color = defineModel<string>('color', { required: true }) // used when background is "custom"
</script>

<template>
  <fieldset class="field bgs">
    <legend>{{ text.backgroundLabel }}</legend>
    <div class="bgs__options">
      <label v-for="(label, key) in text.backgrounds" :key="key" class="bg-option">
        <input v-model="background" type="radio" name="bg" :value="key" class="visually-hidden" />
        <span class="bg-option__swatch" :class="`is-${key}`" :style="key === 'custom' ? { background: color } : undefined" />
        {{ label }}
      </label>
      <input v-if="background === 'custom'" v-model="color" type="color" class="bgs__picker" :aria-label="text.customColorLabel" />
    </div>
  </fieldset>
</template>

<style scoped>
.bgs {
  padding: 0;
  border: 0;
}

.bgs__options {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.bg-option {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 40px;
  padding: 6px 14px 6px 6px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface);
  /* .field label (main.css) styles labels as small mono captions: these are buttons instead */
  font-family: var(--font-body) !important;
  font-size: 0.9rem !important;
  color: var(--fg) !important;
  cursor: pointer;
}

.bg-option:has(input:checked) {
  border-color: var(--accent);
  box-shadow: 0 0 0 1px var(--accent);
}

.bg-option:has(input:focus-visible) {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.bg-option__swatch {
  width: 26px;
  height: 26px;
  border: 1px solid var(--line);
  border-radius: 50%;
}

.bg-option__swatch.is-transparent {
  background: repeating-conic-gradient(#dedbd0 0 25%, #fff 0 50%) 0 0 / 10px 10px;
}

.bg-option__swatch.is-white {
  background: #fff;
}

.bg-option__swatch.is-black {
  background: #000;
}

.bgs__picker {
  width: 40px;
  height: 40px;
  padding: 3px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--surface-2);
  cursor: pointer;
}
</style>
