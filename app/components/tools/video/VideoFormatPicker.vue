<script setup lang="ts">
// Video / Audio switch, quality pills (4K … 360p) and the Download button.
import type { VideoKind } from '~/composables/useVideoDownload'
import { videoText as text } from '~/data/tools/video'

const kind = defineModel<VideoKind>('kind', { required: true })
const quality = defineModel<string>('quality', { required: true })
defineProps<{
  qualities: string[]
  hasAudio: boolean
  upscaleNote: string // explains how many videos the picked quality would upscale, or '' if none
  label: string // the download button's full label, e.g. "Download 720p MP4" or "Download all 3 (720p MP4)"
}>()
defineEmits<{ download: [] }>()
</script>

<template>
  <div class="picker">
    <fieldset v-if="hasAudio" class="group">
      <legend class="eyebrow">{{ text.formatLabel }}</legend>
      <div class="tabs">
        <label v-for="(label, key) in text.formats" :key="key" class="tab">
          <input v-model="kind" type="radio" name="video-kind" :value="key" class="visually-hidden" />
          {{ label }}
        </label>
      </div>
    </fieldset>

    <fieldset v-if="kind === 'video'" class="group">
      <legend class="eyebrow">{{ text.qualityLabel }}</legend>
      <div class="pills">
        <label v-for="q in qualities" :key="q" class="pill">
          <input v-model="quality" type="radio" name="video-quality" :value="q" class="visually-hidden" />
          {{ text.quality(q) }}
          <span v-if="text.badges[q]" class="pill__badge">{{ text.badges[q] }}</span>
        </label>
      </div>
      <p v-if="upscaleNote" class="muted">{{ upscaleNote }}</p>
      <p v-else-if="Number(quality) > 1080" class="muted">{{ text.highResNote }}</p>
    </fieldset>
    <p v-else class="muted">{{ text.audioInfo }}</p>

    <button type="button" class="btn btn--primary go" @click="$emit('download')">
      {{ label }}
      <span aria-hidden="true">↓</span>
    </button>
  </div>
</template>

<style scoped>
.picker {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 18px 28px;
}

.group {
  display: grid;
  flex: 0 1 auto;
  gap: 10px;
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.muted {
  color: var(--muted);
  font-size: 0.9rem;
}

/* Video / Audio switch */
.tabs {
  display: inline-flex;
  justify-self: start;
  gap: 4px;
  padding: 4px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface-2);
}

.tab {
  padding: 8px 16px;
  border-radius: var(--radius-pill);
  color: var(--muted);
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
}

.tab:has(input:checked) {
  background: var(--accent);
  color: var(--bg);
}

.tab:has(input:focus-visible),
.pill:has(input:focus-visible) {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

/* Quality pills */
.pills {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 40px;
  padding: 6px 16px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface-2);
  font-family: var(--font-mono);
  font-size: 0.85rem;
  cursor: pointer;
  transition: border-color 0.2s;
}

.pill:hover {
  border-color: color-mix(in srgb, var(--accent) 50%, var(--line));
}

.pill:has(input:checked) {
  border-color: var(--accent);
  box-shadow: 0 0 0 1px var(--accent);
  color: var(--accent);
}

.pill__badge {
  padding: 1px 5px;
  border-radius: 4px;
  background: color-mix(in srgb, var(--warm) 20%, transparent);
  color: var(--warm);
  font-size: 0.65rem;
  font-weight: 700;
}

.go {
  justify-self: start;
  gap: 10px;
}

@media (max-width: 719px) {
  .go {
    justify-self: stretch;
  }
}
</style>
