<script setup lang="ts">
// "Your file is ready" box after a download, with Save again / Choose another format.
import type { VideoFile } from '~/composables/useVideoDownload'
import { videoText as text } from '~/data/tools/video'

defineProps<{ file: VideoFile }>()
defineEmits<{ other: [] }>()
</script>

<template>
  <div class="done" role="status">
    <span class="done__check" aria-hidden="true">✓</span>
    <div class="done__text">
      <strong>{{ text.doneTitle }}</strong>
      <span class="muted">{{ text.doneHint }}</span>
      <span class="done__file">{{ file.name }} · {{ formatBytes(file.size) }}</span>
    </div>
    <div class="done__actions">
      <a :href="file.url" :download="file.name" class="btn btn--small btn--primary">{{ text.saveAgain }} ↓</a>
      <button type="button" class="btn btn--small" @click="$emit('other')">{{ text.otherFormat }}</button>
    </div>
  </div>
</template>

<style scoped>
.done {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  gap: 12px 14px;
  padding: 16px;
  border: 1px solid color-mix(in srgb, var(--accent) 40%, var(--line));
  border-radius: 14px;
  background: color-mix(in srgb, var(--accent) 6%, var(--surface-2));
}

.done__check {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--accent);
  color: var(--bg);
  font-weight: 700;
}

.done__text {
  display: grid;
  gap: 2px;
  min-width: 0;
}

.muted {
  color: var(--muted);
  font-size: 0.9rem;
}

.done__file {
  overflow: hidden;
  font-family: var(--font-mono);
  font-size: 0.8rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.done__actions {
  display: flex;
  flex-wrap: wrap;
  grid-column: 1 / -1;
  gap: 8px;
}
</style>
