<script setup lang="ts">
// Ways to add a photo: drop zone / file picker, camera (phones), photo library, clipboard, image link.
import { ACCEPTED, MAX_MB } from '~/composables/useBackgroundRemoval'
import { removeBgText as text } from '~/data/tools/removeBg'

const link = defineModel<string>('link', { required: true })
defineProps<{ isTouch: boolean; linkLoading: boolean }>()
const emit = defineEmits<{ pick: [file: File]; paste: []; loadLink: [] }>()

function onPick(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (file) emit('pick', file)
  input.value = '' // so choosing the same file again still triggers a change
}
</script>

<template>
  <div class="start">
    <FileDropZone
      icon="removebg"
      :accept="ACCEPTED"
      :title="text.dropTitle"
      :hint="isTouch ? text.dropHintTouch : text.dropHint"
      :limits="text.dropLimits(MAX_MB)"
      @pick="$emit('pick', $event)"
    />

    <section class="sources" :aria-label="text.sourcesTitle">
      <p class="eyebrow">{{ text.sourcesTitle }}</p>

      <label v-if="isTouch" class="source">
        <input type="file" accept="image/*" capture="environment" class="visually-hidden" @change="onPick" />
        <span class="source__icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l2-3h6l2 3h3v11H4z" /><circle cx="12" cy="13" r="3.5" /></svg>
        </span>
        <span class="source__text"><strong>{{ text.camera.title }}</strong><span>{{ text.camera.hint }}</span></span>
      </label>

      <label class="source">
        <input type="file" accept="image/*" class="visually-hidden" @change="onPick" />
        <span class="source__icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="3" /><circle cx="9" cy="10" r="1.6" /><path d="m21 16-5-5-8 8" /></svg>
        </span>
        <span class="source__text"><strong>{{ text.gallery.title }}</strong><span>{{ text.gallery.hint }}</span></span>
      </label>

      <button type="button" class="source" @click="$emit('paste')">
        <span class="source__icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="4" width="12" height="17" rx="2" /><path d="M9 4V3h6v1M9 10h6M9 14h4" /></svg>
        </span>
        <span class="source__text"><strong>{{ text.clipboard.title }}</strong><span>{{ text.clipboard.hint }}</span></span>
      </button>

      <form class="source source--link" novalidate @submit.prevent="$emit('loadLink')">
        <span class="source__icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1" /><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1" /></svg>
        </span>
        <span class="source__text">
          <strong><label for="rmbg-link">{{ text.link.title }}</label></strong>
          <span>{{ text.link.hint }}</span>
          <span class="source__row">
            <input id="rmbg-link" v-model="link" type="url" inputmode="url" class="input source__input" :placeholder="text.link.placeholder" />
            <button type="submit" class="btn btn--small" :disabled="linkLoading">{{ text.link.load }}</button>
          </span>
        </span>
      </form>
    </section>
  </div>
</template>

<style scoped>
/* Drop zone on the left, other sources on the right (stacked on phones) */
.start {
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr);
  gap: 20px;
}

@media (max-width: 819px) {
  .start {
    grid-template-columns: minmax(0, 1fr);
  }
}

/* ---------- Other sources ---------- */
.sources {
  display: grid;
  align-content: start;
  gap: 10px;
}

.source {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  width: 100%;
  padding: 14px 16px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  background: var(--surface);
  text-align: left;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s;
}

.source:hover,
.source:focus-within {
  border-color: var(--muted);
}

.source:focus-within {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.source--link {
  cursor: default;
}

.source__icon {
  display: grid;
  flex: none;
  place-items: center;
  width: 40px;
  height: 40px;
  border: 1px solid var(--line);
  border-radius: 10px;
  color: var(--fg);
}

.source__text {
  display: grid;
  flex: 1;
  min-width: 0;
  gap: 2px;
}

.source__text strong {
  font-weight: 600;
}

.source__text > span {
  color: var(--muted);
  font-size: 0.85rem;
}

.source__row {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.source__input {
  min-height: 40px;
  padding: 6px 12px;
  font-size: 0.9rem;
}
</style>
