<script setup lang="ts">
// Initial drag-and-drop / click-to-choose area, shown before a video is picked.
import { SUBTITLE_MAX_MB } from '~/composables/useSubtitleGenerator'
import { subtitleText as text } from '~/data/tools/subtitle'

const emit = defineEmits<{ pick: [file: File] }>()

const dragging = ref(false)

function onPick(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (file) emit('pick', file)
  input.value = ''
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
    <input type="file" accept="video/mp4,video/quicktime,video/webm" class="visually-hidden" @change="onPick" />
    <span class="drop__icon" aria-hidden="true"><ToolIcon name="subtitle" /></span>
    <span class="drop__title">{{ text.dropTitle }}</span>
    <span class="drop__hint">{{ text.dropHint }}</span>
    <span class="drop__limits">{{ text.dropLimits(SUBTITLE_MAX_MB) }}</span>
  </label>
</template>

<style scoped>
.drop {
  display: grid;
  justify-items: center;
  gap: 8px;
  padding: clamp(48px, 10vw, 96px) 24px;
  border: 2px dashed var(--line);
  border-radius: var(--radius);
  background: var(--surface);
  text-align: center;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s;
}

.drop:hover,
.drop.is-dragging {
  border-color: var(--accent);
  background: color-mix(in srgb, var(--accent) 6%, var(--surface));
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
  border-radius: 18px;
  background: var(--surface-2);
  color: var(--accent);
}

.drop__title {
  font-family: var(--font-display);
  font-size: 1.3rem;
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
