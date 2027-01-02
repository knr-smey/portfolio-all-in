<script setup lang="ts" generic="T extends string">
// Pick one: radio buttons shown as cards, each with a short explanation.
defineProps<{ label: string; /** The heading above already says it */ hideLabel?: boolean; options: { key: T; name: string; about: string }[] }>()
const chosen = defineModel<T>({ required: true })
const name = useId()
</script>

<template>
  <fieldset class="choice">
    <legend :class="{ 'visually-hidden': hideLabel }">{{ label }}</legend>
    <label v-for="option in options" :key="option.key" class="option">
      <input v-model="chosen" type="radio" :name="name" :value="option.key" />
      <span><strong>{{ option.name }}</strong><small>{{ option.about }}</small></span>
    </label>
  </fieldset>
</template>

<style scoped>
.choice { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 210px), 1fr)); gap: 12px; min-width: 0; padding: 0; border: 0; }
legend { margin-bottom: 8px; padding: 0; color: var(--muted); font-size: 0.875rem; font-weight: 500; }
.option { display: flex; align-items: baseline; gap: 10px; padding: 14px; border: 1px solid var(--line); border-radius: var(--radius-sm); background: var(--bg); cursor: var(--cursor-mac-pointer); transition: border-color 0.2s; }
.option:hover { border-color: var(--muted); }
.option:has(:checked) { border-color: var(--accent); background: color-mix(in srgb, var(--accent) 10%, var(--surface)); }
.option:has(:focus-visible) { outline: 2px solid var(--accent); outline-offset: 2px; }
input { flex: none; accent-color: var(--accent); outline: none; }
small { display: block; margin-top: 2px; color: var(--muted); font-size: 0.85rem; }
</style>
