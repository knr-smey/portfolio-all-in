<script setup lang="ts">
// Drag-and-drop / click-to-choose area shared by the tools that take a file.
import type { ToolIconName } from '~/data/tools'

defineProps<{ icon: ToolIconName; accept: string[]; title: string; hint: string; limits: string }>()
const emit = defineEmits<{ pick: [file: File] }>()

const dragging = ref(false)

function onPick(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (file) emit('pick', file)
  input.value = '' // so choosing the same file again still triggers a change
}

function onDrop(e: DragEvent) {
  dragging.value = false
  const file = e.dataTransfer?.files?.[0]
  if (file) emit('pick', file)
}
</script>

<template>
  <label
    class="drop"
    :class="{ 'is-dragging': dragging }"
    @dragover.prevent="dragging = true"
    @dragleave="dragging = false"
    @drop.prevent="onDrop"
  >
    <input type="file" :accept="accept.join(',')" class="visually-hidden" @change="onPick" />
    <span class="drop__icon" aria-hidden="true"><ToolIcon :name="icon" /></span>
    <span class="drop__title">{{ title }}</span>
    <span class="drop__hint">{{ hint }}</span>
    <span class="drop__limits">{{ limits }}</span>
  </label>
</template>

<style scoped>
.drop {
  display: grid;
  justify-items: center;
  gap: 8px;
  padding: clamp(40px, 8vw, 80px) 24px;
  border: 1px dashed var(--muted);
  border-radius: var(--radius);
  background: var(--surface);
  text-align: center;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s;
}

.drop:hover,
.drop.is-dragging {
  border-color: var(--fg);
  background: var(--surface-2);
}

.drop:focus-within {
  outline: 2px solid var(--accent);
  outline-offset: 3px;
}

.drop__icon {
  display: grid;
  place-items: center;
  width: 64px;
  height: 64px;
  margin-bottom: 8px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  color: var(--fg);
}

.drop__title {
  font-family: var(--font-display);
  font-size: 1.15rem;
  font-weight: 600;
}

.drop__hint {
  color: var(--muted);
}

.drop__limits {
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--muted);
}
</style>
