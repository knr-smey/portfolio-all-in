<script setup lang="ts">
// Background remover tool: add a photo, see the cut-out, pick a background, download a PNG.
// The logic lives in useBackgroundRemoval(); this file only lays out the parts.
import type { Background } from './BackgroundPicker.vue'
import { removeBgText as text } from '~/data/tools/removeBg'

const BG_COLORS: Record<Exclude<Background, 'transparent' | 'custom'>, string> = { white: '#ffffff', black: '#000000' }

const { status, error, originalUrl, resultUrl, link, linkLoading, process, reset, pasteFromClipboard, loadFromLink, download } =
  useBackgroundRemoval()

const background = ref<Background>('transparent')
const customColor = ref('#d97757')
const bgColor = computed(() => {
  if (background.value === 'transparent') return ''
  if (background.value === 'custom') return customColor.value
  return BG_COLORS[background.value]
})

// Phones / tablets: show the camera option and touch wording (set after mount to match server HTML)
const isTouch = ref(false)
onMounted(() => (isTouch.value = !hasFinePointer()))
</script>

<template>
  <div class="remover">
    <ImagePicker
      v-if="status === 'idle' || status === 'error'"
      v-model:link="link"
      :is-touch="isTouch"
      :link-loading="linkLoading"
      @pick="process"
      @paste="pasteFromClipboard"
      @load-link="loadFromLink"
    />

    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <RemovalWorking v-if="status === 'working'" :image-url="originalUrl" />

    <div v-if="status === 'done'" class="result">
      <CompareSlider :original-url="originalUrl" :result-url="resultUrl" :matte="bgColor" />

      <div class="controls">
        <BackgroundPicker v-model="background" v-model:color="customColor" />
        <div class="actions">
          <button type="button" class="btn btn--primary" @click="download(bgColor)">{{ text.download }} ↓</button>
          <button type="button" class="btn" @click="reset">{{ text.another }}</button>
        </div>
      </div>
    </div>

    <p class="note">🔒 {{ text.privacy }} {{ text.bestFor }}</p>
  </div>
</template>

<style scoped>
.remover {
  display: grid;
  gap: 20px;
}

.error {
  color: var(--danger);
}

.result {
  display: grid;
  gap: 20px;
}

.controls {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  justify-content: space-between;
  gap: 20px;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.note {
  color: var(--muted);
  font-size: 0.9rem;
}
</style>
