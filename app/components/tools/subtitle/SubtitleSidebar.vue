<script setup lang="ts">
// Right-hand panel: file info, language settings, generate button, and once done, per-language
// .srt downloads — the "properties panel" half of the editor layout.
import { subtitleLanguages, subtitleText as text } from '~/data/tools/subtitle'

defineProps<{
  fileName: string
  duration: number
  sourceLang: string
  targetLangs: string[]
  status: 'idle' | 'generating' | 'done'
  stageLabel: string
}>()
const emit = defineEmits<{
  'update:sourceLang': [code: string]
  toggleTarget: [code: string]
  generate: []
  download: [code: string]
  reset: []
}>()
</script>

<template>
  <aside class="sidebar">
    <div class="file">
      <span class="file__icon" aria-hidden="true"><ToolIcon name="subtitle" /></span>
      <div class="file__text">
        <strong class="file__name" :title="fileName">{{ fileName }}</strong>
        <span v-if="duration" class="muted">{{ text.duration }}: {{ formatDuration(duration) }}</span>
      </div>
      <button type="button" class="link-btn" @click="$emit('reset')">{{ text.reset }}</button>
    </div>

    <div class="field">
      <label for="source-lang" class="eyebrow">{{ text.sourceLabel }}</label>
      <select
        id="source-lang"
        class="select"
        :value="sourceLang"
        :disabled="status === 'generating'"
        @change="$emit('update:sourceLang', ($event.target as HTMLSelectElement).value)"
      >
        <option v-for="lang in subtitleLanguages" :key="lang.code" :value="lang.code">{{ lang.label }}</option>
      </select>
    </div>

    <fieldset class="field">
      <legend class="eyebrow">{{ text.targetLabel }}</legend>
      <div class="checks">
        <label v-for="lang in subtitleLanguages" :key="lang.code" class="check">
          <input
            type="checkbox"
            :checked="targetLangs.includes(lang.code)"
            :disabled="status === 'generating'"
            @change="$emit('toggleTarget', lang.code)"
          />
          {{ lang.label }}
        </label>
      </div>
    </fieldset>

    <button
      type="button"
      class="btn btn--primary go"
      :disabled="status === 'generating' || !targetLangs.length"
      @click="$emit('generate')"
    >
      {{ status === 'generating' ? text.generating : text.generate }}
    </button>
    <p v-if="status === 'generating'" class="stage" role="status" aria-live="polite">{{ stageLabel }}</p>

    <div v-if="status === 'done'" class="downloads">
      <button v-for="lang in targetLangs" :key="lang" type="button" class="btn btn--small" @click="$emit('download', lang)">
        {{ text.downloadSrt(subtitleLanguages.find((l) => l.code === lang)?.label ?? lang) }} ↓
      </button>
    </div>

    <p class="demo-note">{{ text.demoNote }}</p>
  </aside>
</template>

<style scoped>
.sidebar {
  display: grid;
  align-content: start;
  gap: 18px;
  padding: clamp(14px, 2vw, 20px);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface);
}

.file {
  display: flex;
  align-items: center;
  gap: 12px;
}

.file__icon {
  display: grid;
  flex: none;
  place-items: center;
  width: 40px;
  height: 40px;
  border-radius: 12px;
  background: var(--surface-2);
  color: var(--accent);
}

.file__text {
  display: grid;
  min-width: 0;
  gap: 2px;
}

.file__name {
  overflow: hidden;
  font-size: 0.9rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.muted {
  color: var(--muted);
  font-size: 0.8rem;
}

.link-btn {
  flex: none;
  margin-left: auto;
  color: var(--muted);
  font-size: 0.8rem;
  text-decoration: underline;
  text-underline-offset: 2px;
  cursor: pointer;
}

.link-btn:hover {
  color: var(--fg);
}

.field {
  display: grid;
  gap: 8px;
  margin: 0;
  padding: 0;
  border: 0;
}

.select {
  min-height: 42px;
  padding: 8px 12px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--surface-2);
  color: var(--fg);
  font: inherit;
}

.checks {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.check {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--surface-2);
  font-size: 0.9rem;
  cursor: pointer;
}

.check:has(input:checked) {
  border-color: var(--accent);
  color: var(--accent);
}

.go {
  justify-self: stretch;
}

.stage {
  margin-top: -8px;
  color: var(--muted);
  font-size: 0.85rem;
}

.downloads {
  display: grid;
  gap: 8px;
}

.demo-note {
  padding-top: 10px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 0.78rem;
  line-height: 1.5;
}
</style>
