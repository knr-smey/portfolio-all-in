<script setup lang="ts">
// One row of a batch: thumbnail + title while looking it up, an error with Try again, or the
// progress bar / ready box once a download for it has started. Quality is picked once for the
// whole batch (see VideoDownloader.vue), so this card has no format picker of its own.
import type { VideoEntry, VideoStage } from '~/composables/useVideoDownload'
import { videoText as text } from '~/data/tools/video'

defineProps<{
  entry: VideoEntry
  stage: VideoStage
  indeterminate: boolean
  choiceLabel: string
}>()
defineEmits<{ retry: []; remove: []; cancel: []; other: [] }>()
</script>

<template>
  <article class="card">
    <button type="button" class="remove" :aria-label="text.remove" @click="$emit('remove')">✕</button>

    <template v-if="entry.status === 'loading'">
      <span class="skeleton skeleton--media" />
      <div class="details">
        <span class="skeleton skeleton--short" />
        <span class="skeleton" />
        <p class="muted">{{ text.loading }}</p>
      </div>
    </template>

    <template v-else-if="entry.status === 'error'">
      <span class="media media--error" aria-hidden="true"><ToolIcon name="video" /></span>
      <div class="details">
        <p class="link" :title="entry.link">{{ entry.link }}</p>
        <p class="error" role="alert">{{ entry.error }}</p>
        <button type="button" class="btn btn--small" @click="$emit('retry')">{{ text.retry }}</button>
      </div>
    </template>

    <template v-else-if="entry.video">
      <VideoThumb :video="entry.video" :progress="entry.job ? entry.progress : null" :indeterminate="indeterminate" />
      <div class="details">
        <p class="meta">
          <span class="meta__platform">{{ entry.video.platform }}</span>
          <span v-if="entry.video.uploader" class="meta__by">{{ entry.video.uploader }}</span>
        </p>
        <h2 class="title" :title="entry.video.title">{{ entry.video.title }}</h2>

        <VideoProgressPanel
          v-if="entry.job && entry.progress"
          :progress="entry.progress"
          :stage="stage"
          :indeterminate="indeterminate"
          :choice-label="choiceLabel"
          @cancel="$emit('cancel')"
        />
        <VideoReady v-else-if="entry.file" :file="entry.file" @other="$emit('other')" />
        <p v-else class="muted">{{ text.queuedHint }}</p>
      </div>
    </template>
  </article>
</template>

<style scoped>
.card {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 5fr) minmax(0, 6fr);
  align-items: start;
  gap: clamp(20px, 3vw, 36px);
  padding: clamp(14px, 2vw, 24px);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}

.remove {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 1;
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  border: 1px solid var(--line);
  border-radius: 50%;
  background: var(--surface);
  color: var(--muted);
  cursor: pointer;
  transition: color 0.2s, border-color 0.2s;
}

.remove:hover {
  border-color: color-mix(in srgb, var(--danger) 50%, transparent);
  color: var(--danger);
}

.remove:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.details {
  display: grid;
  align-content: start;
  gap: 14px;
  min-width: 0;
}

.muted {
  color: var(--muted);
  font-size: 0.9rem;
}

.error {
  color: var(--danger);
}

.link {
  overflow: hidden;
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.8rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  font-size: 0.85rem;
}

.meta__platform {
  padding: 3px 10px;
  border-radius: var(--radius-pill);
  background: color-mix(in srgb, var(--accent) 14%, transparent);
  color: var(--accent);
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

.meta__by {
  overflow: hidden;
  color: var(--muted);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.title {
  display: -webkit-box;
  overflow: hidden;
  font-size: clamp(1.05rem, 2vw, 1.3rem);
  font-weight: 600;
  line-height: 1.35;
  overflow-wrap: anywhere;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.media--error {
  display: grid;
  aspect-ratio: 16 / 10;
  place-items: center;
  border-radius: 14px;
  background: var(--surface-2);
  color: var(--muted);
}

/* Loading placeholder while the video is looked up */
.skeleton {
  display: block;
  height: 18px;
  border-radius: 6px;
  background: var(--surface-2);
  animation: pulse 1.4s ease-in-out infinite;
}

.skeleton--media {
  height: auto;
  aspect-ratio: 16 / 10;
  border-radius: 14px;
}

.skeleton--short {
  width: 40%;
}

@keyframes pulse {
  50% {
    opacity: 0.5;
  }
}

@media (max-width: 719px) {
  .card {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (prefers-reduced-motion: reduce) {
  .skeleton {
    animation: none;
  }
}
</style>
