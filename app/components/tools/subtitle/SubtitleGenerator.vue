<script setup lang="ts">
import { SUBTITLE_ACCEPTED, SUBTITLE_MAX_MB } from '~/composables/useSubtitleGenerator'
import { subtitleText as text } from '~/data/tools/subtitle'

// Subtitle generator tool: drop a video with voiceover, pick languages, generate timed captions.
// See useSubtitleGenerator.ts for why generate() is currently a mocked pipeline.
const {
  file,
  videoUrl,
  duration,
  currentTime,
  error,
  sourceLang,
  targetLangs,
  status,
  stageLabel,
  tracks,
  activeTrack,
  pickFile,
  onLoadedMetadata,
  toggleTarget,
  generate,
  downloadSrt,
  seekTo,
  reset,
} = useSubtitleGenerator()
</script>

<template>
  <div class="generator">
    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <FileDropZone
      v-if="!file"
      icon="subtitle"
      :accept="SUBTITLE_ACCEPTED"
      :title="text.dropTitle"
      :hint="text.dropHint"
      :limits="text.dropLimits(SUBTITLE_MAX_MB)"
      @pick="pickFile"
    />

    <SubtitleEditor
      v-else
      :video-url="videoUrl"
      :file-name="file.name"
      :duration="duration"
      :current-time="currentTime"
      :source-lang="sourceLang"
      :target-langs="targetLangs"
      :status="status"
      :stage-label="stageLabel"
      :tracks="tracks"
      :active-track="activeTrack"
      @update:source-lang="sourceLang = $event"
      @toggle-target="toggleTarget"
      @generate="generate"
      @download="downloadSrt"
      @reset="reset"
      @loadedmetadata="onLoadedMetadata"
      @seek="seekTo"
    />
  </div>
</template>

<style scoped>
.generator {
  display: grid;
  gap: 20px;
}

.error {
  color: var(--danger);
}
</style>
