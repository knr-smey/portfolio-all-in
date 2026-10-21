<script setup lang="ts">
// Thumbnail with the video length, and a progress ring on top while downloading.
import type { VideoInfo, VideoProgress } from '~/composables/useVideoDownload'
import { videoText as text } from '~/data/tools/video'

const props = defineProps<{
  video: VideoInfo
  progress: VideoProgress | null // null when not downloading
  indeterminate: boolean
}>()

// Ring circumference for r=26
const RING = 2 * Math.PI * 26

const failed = ref(false)
watch(() => props.video.thumbnail, () => (failed.value = false))
</script>

<template>
  <!-- Blurred copy fills the frame, so tall TikToks and square covers don't get black bars -->
  <div class="media" :class="{ 'is-busy': progress }">
    <template v-if="video.thumbnail && !failed">
      <img :src="video.thumbnail" alt="" referrerpolicy="no-referrer" class="media__backdrop" aria-hidden="true" />
      <img
        :src="video.thumbnail"
        :alt="text.thumbnailAlt(video.title)"
        referrerpolicy="no-referrer"
        class="media__img"
        @error="failed = true"
      />
    </template>
    <span v-else class="media__fallback" aria-hidden="true"><ToolIcon name="video" /></span>
    <span v-if="video.duration" class="media__time">{{ formatDuration(video.duration) }}</span>

    <span v-if="progress" class="ring" :class="{ 'is-indeterminate': indeterminate }" aria-hidden="true">
      <svg viewBox="0 0 60 60" width="64" height="64">
        <circle cx="30" cy="30" r="26" class="ring__track" />
        <circle
          cx="30"
          cy="30"
          r="26"
          class="ring__fill"
          :stroke-dasharray="RING"
          :stroke-dashoffset="indeterminate ? RING * 0.7 : RING * (1 - progress.percent / 100)"
        />
      </svg>
      <span v-if="!indeterminate" class="ring__label">{{ progress.percent }}%</span>
    </span>
  </div>
</template>

<style scoped>
.media {
  position: relative;
  display: block;
  overflow: hidden;
  aspect-ratio: 16 / 10;
  border-radius: 14px;
  background: var(--surface-2);
  isolation: isolate;
}

.media__backdrop {
  position: absolute;
  inset: -10%;
  z-index: -1;
  width: 120%;
  height: 120%;
  object-fit: cover;
  filter: blur(28px) saturate(1.2) brightness(0.7);
}

.media__img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.media.is-busy .media__img {
  filter: brightness(0.45);
  transition: filter 0.3s;
}

.media__fallback {
  display: grid;
  place-items: center;
  height: 100%;
  color: var(--muted);
}

.media__time {
  position: absolute;
  right: 10px;
  bottom: 10px;
  padding: 3px 9px;
  border-radius: 8px;
  background: rgb(12 14 24 / 0.75);
  color: #fff;
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

.ring {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
}

.ring > * {
  grid-area: 1 / 1;
}

.ring svg {
  transform: rotate(-90deg);
  filter: drop-shadow(0 0 10px color-mix(in srgb, var(--accent) 50%, transparent));
}

.ring__track {
  fill: rgb(12 14 24 / 0.55);
  stroke: rgb(255 255 255 / 0.18);
  stroke-width: 4;
}

.ring__fill {
  fill: none;
  stroke: var(--accent);
  stroke-width: 4;
  stroke-linecap: round;
  transition: stroke-dashoffset 0.5s ease;
}

.ring.is-indeterminate svg {
  animation: spin 1s linear infinite;
}

.ring__label {
  color: #fff;
  font-family: var(--font-mono);
  font-size: 0.85rem;
  font-weight: 700;
}

@keyframes spin {
  from {
    transform: rotate(-90deg);
  }
  to {
    transform: rotate(270deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .ring.is-indeterminate svg {
    animation: none;
  }
}
</style>
