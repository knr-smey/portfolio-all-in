<script setup lang="ts">
// Video downloader tool: paste a TikTok / YouTube / Facebook link, pick a quality, download.
// The logic lives in useVideoDownload(); this file only lays out the parts.
import { videoText as text } from '~/data/tools/video'

const {
  link,
  status,
  error,
  video,
  kind,
  quality,
  job,
  progress,
  file,
  videoQualities,
  hasAudio,
  choiceLabel,
  stage,
  indeterminate,
  findVideo,
  startDownload,
  cancel,
  pasteLink,
} = useVideoDownload()
</script>

<template>
  <div class="downloader">
    <VideoLinkForm v-model="link" :disabled="status === 'loading'" @submit="findVideo" @paste="pasteLink" />

    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <div v-if="status === 'loading'" class="card" role="status" aria-live="polite">
      <span class="skeleton skeleton--media" />
      <div class="details">
        <span class="skeleton skeleton--short" />
        <span class="skeleton" />
        <p class="muted">{{ text.loading }}</p>
      </div>
    </div>

    <article v-if="status === 'ready' && video" class="card">
      <VideoThumb :video="video" :progress="job ? progress : null" :indeterminate="indeterminate" />

      <div class="details">
        <p class="meta">
          <span class="meta__platform">{{ video.platform }}</span>
          <span v-if="video.uploader" class="meta__by">{{ video.uploader }}</span>
        </p>
        <h2 class="title" :title="video.title">{{ video.title }}</h2>

        <VideoFormatPicker
          v-if="!job && !file"
          v-model:kind="kind"
          v-model:quality="quality"
          :qualities="videoQualities"
          :has-audio="hasAudio"
          :choice-label="choiceLabel"
          @download="startDownload"
        />
        <VideoProgressPanel
          v-else-if="job && progress"
          :progress="progress"
          :stage="stage"
          :indeterminate="indeterminate"
          :choice-label="choiceLabel"
          @cancel="cancel"
        />
        <VideoReady v-else-if="file" :file="file" @other="file = null" />
      </div>
    </article>

    <p class="note">🔒 {{ text.note }}</p>
  </div>
</template>

<style scoped>
.downloader {
  display: grid;
  gap: 20px;
}

.error {
  color: var(--danger);
}

.muted {
  color: var(--muted);
  font-size: 0.9rem;
}

/* Thumbnail on the left, details on the right (stacked on phones) */
.card {
  display: grid;
  grid-template-columns: minmax(0, 5fr) minmax(0, 6fr);
  align-items: start;
  gap: clamp(20px, 3vw, 36px);
  padding: clamp(14px, 2vw, 24px);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}

.details {
  display: grid;
  align-content: start;
  gap: 14px;
  min-width: 0;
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

.note {
  color: var(--muted);
  font-size: 0.9rem;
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
