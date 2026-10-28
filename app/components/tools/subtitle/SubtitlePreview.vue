<script setup lang="ts">
// The preview pane: the picked video, playing with the active subtitle track burned on as an
// overlay (not actually burned into the file — just shown while scrubbing, like an editor preview).
import type { SubtitleCue } from '~/composables/useSubtitleGenerator'

const props = defineProps<{
  videoUrl: string
  currentTime: number
  activeCue: SubtitleCue | null
}>()
const emit = defineEmits<{ loadedmetadata: [seconds: number]; timeupdate: [seconds: number] }>()

const videoEl = ref<HTMLVideoElement>()

function onLoadedMetadata() {
  if (videoEl.value) emit('loadedmetadata', videoEl.value.duration)
}

function onTimeUpdate() {
  if (videoEl.value) emit('timeupdate', videoEl.value.currentTime)
}

watch(
  () => props.currentTime,
  (t) => {
    if (videoEl.value && Math.abs(videoEl.value.currentTime - t) > 0.25) videoEl.value.currentTime = t
  },
)
</script>

<template>
  <div class="preview">
    <video
      ref="videoEl"
      :src="videoUrl"
      class="preview__video"
      controls
      playsinline
      @loadedmetadata="onLoadedMetadata"
      @timeupdate="onTimeUpdate"
    />
    <p v-if="activeCue" class="preview__caption">{{ activeCue.text }}</p>
  </div>
</template>

<style scoped>
.preview {
  position: relative;
  display: grid;
  overflow: hidden;
  border-radius: var(--radius);
  background: #000;
}

.preview__video {
  display: block;
  width: 100%;
  max-height: 60vh;
  aspect-ratio: 16 / 9;
  object-fit: contain;
}

.preview__caption {
  position: absolute;
  right: 12px;
  bottom: 64px;
  left: 12px;
  padding: 6px 14px;
  border-radius: 8px;
  background: rgb(0 0 0 / 0.72);
  color: #fff;
  font-size: 0.95rem;
  text-align: center;
  text-wrap: balance;
}
</style>
