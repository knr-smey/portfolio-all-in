<script setup lang="ts">
// Editor layout, shown once a video is picked: preview + settings side by side, timeline below
// spanning the full width — the familiar video-editor arrangement.
import type { SubtitleCue, Track } from '~/composables/useSubtitleGenerator'

const props = defineProps<{
  videoUrl: string
  fileName: string
  duration: number
  currentTime: number
  sourceLang: string
  targetLangs: string[]
  status: 'idle' | 'generating' | 'done'
  stageLabel: string
  tracks: Track
  activeTrack: string
}>()
const emit = defineEmits<{
  'update:sourceLang': [code: string]
  toggleTarget: [code: string]
  generate: []
  download: [code: string]
  reset: []
  loadedmetadata: [seconds: number]
  seek: [seconds: number]
}>()

const activeCue = computed<SubtitleCue | null>(() => {
  const cues = props.tracks[props.activeTrack]
  if (!cues) return null
  return cues.find((c) => props.currentTime >= c.start && props.currentTime <= c.end) ?? null
})
</script>

<template>
  <div class="editor">
    <div class="top">
      <SubtitlePreview
        :video-url="videoUrl"
        :current-time="currentTime"
        :active-cue="activeCue"
        @loadedmetadata="emit('loadedmetadata', $event)"
        @timeupdate="emit('seek', $event)"
      />
      <SubtitleSidebar
        :file-name="fileName"
        :duration="duration"
        :source-lang="sourceLang"
        :target-langs="targetLangs"
        :status="status"
        :stage-label="stageLabel"
        @update:source-lang="emit('update:sourceLang', $event)"
        @toggle-target="emit('toggleTarget', $event)"
        @generate="emit('generate')"
        @download="emit('download', $event)"
        @reset="emit('reset')"
      />
    </div>

    <SubtitleTimeline :tracks="tracks" :duration="duration" :current-time="currentTime" @seek="emit('seek', $event)" />
  </div>
</template>

<style scoped>
.editor {
  display: grid;
  gap: 16px;
}

.top {
  display: grid;
  grid-template-columns: minmax(0, 7fr) minmax(260px, 4fr);
  align-items: start;
  gap: 16px;
}

@media (max-width: 919px) {
  .top {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
