<script setup lang="ts">
// Video downloader tool: paste up to 5 TikTok / YouTube / Facebook links, pick one quality, and
// download them all at once. The logic lives in useVideoDownload(); this file only lays out the parts.
const {
  links,
  canAddLink,
  maxLinks,
  searching,
  error,
  entries,
  kind,
  quality,
  videoQualities,
  hasAudio,
  upscaleNote,
  choiceLabel,
  downloadLabel,
  anyPending,
  addLink,
  removeLink,
  pasteLink,
  findVideos,
  startAll,
  retryEntry,
  removeEntry,
  cancelEntry,
  resetEntry,
  stageOf,
  indeterminateOf,
} = useVideoDownload()
</script>

<template>
  <div class="downloader">
    <VideoLinkForm
      v-model="links"
      :disabled="searching"
      :can-add="canAddLink"
      :max-links="maxLinks"
      @add="addLink"
      @remove="removeLink"
      @paste="pasteLink"
      @submit="findVideos"
    />

    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <div v-if="entries.length" class="results">
      <VideoEntryCard
        v-for="entry in entries"
        :key="entry.id"
        :entry="entry"
        :stage="stageOf(entry)"
        :indeterminate="indeterminateOf(entry)"
        :choice-label="choiceLabel"
        @retry="retryEntry(entry)"
        @remove="removeEntry(entry.id)"
        @cancel="cancelEntry(entry)"
        @other="resetEntry(entry)"
      />
    </div>

    <div v-if="anyPending" class="card">
      <VideoFormatPicker
        v-model:kind="kind"
        v-model:quality="quality"
        :qualities="videoQualities"
        :has-audio="hasAudio"
        :upscale-note="upscaleNote"
        :label="downloadLabel"
        @download="startAll"
      />
    </div>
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

.results {
  display: grid;
  gap: 16px;
}

.card {
  padding: clamp(14px, 2vw, 24px);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}
</style>
