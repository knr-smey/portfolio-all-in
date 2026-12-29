<script setup lang="ts">
import type { TimelineKind } from '~/utils/timeline'
import { adminText } from '~/data/admin'

/** Same as a TimelineEntry, but every field is plain text; highlights are one per line. */
export interface EntryDraft {
  id: number
  slug?: string
  isPublic: boolean
  period: string
  title: string
  place: string
  description: string
  highlights: string
}

const entry = defineModel<EntryDraft>({ required: true })
const props = defineProps<{ kind: TimelineKind; /** Error messages by field name */ errors: Record<string, string>; first: boolean; last: boolean }>()
defineEmits<{ move: [step: -1 | 1]; remove: [] }>()

const text = adminText.editor
const placeholders = computed(() => text.placeholders[props.kind])
const uid = useId()

const lines = [
  { name: 'title', label: text.entryTitle },
  { name: 'place', label: text.place },
  { name: 'period', label: text.period },
] as const
const areas = [
  { name: 'description', label: text.description, rows: 3 },
  { name: 'highlights', label: text.highlights, rows: 5 },
] as const
</script>

<template>
  <fieldset class="card entry">
    <legend class="visually-hidden">{{ entry.title || text.newEntry }}</legend>

    <div class="entry__top">
      <p class="entry__name" aria-hidden="true">{{ entry.title || text.newEntry }}</p>
      <button type="button" class="btn btn--small" :disabled="first" :aria-label="text.up" :title="text.up" @click="$emit('move', -1)">↑</button>
      <button type="button" class="btn btn--small" :disabled="last" :aria-label="text.down" :title="text.down" @click="$emit('move', 1)">↓</button>
      <button type="button" class="btn btn--small entry__remove" @click="$emit('remove')">{{ text.remove }}</button>
    </div>

    <label><input v-model="entry.isPublic" type="checkbox"> Show on public site</label>

    <div class="entry__lines">
      <div v-for="line in lines" :key="line.name" class="field">
        <label :for="`${uid}-${line.name}`">{{ line.label }}</label>
        <input
          :id="`${uid}-${line.name}`"
          v-model="entry[line.name]"
          class="input"
          :placeholder="placeholders[line.name]"
          :aria-invalid="!!errors[line.name]"
          :aria-describedby="errors[line.name] ? `${uid}-${line.name}-error` : undefined"
        />
        <p v-if="errors[line.name]" :id="`${uid}-${line.name}-error`" class="error">{{ errors[line.name] }}</p>
      </div>
    </div>

    <div v-for="area in areas" :key="area.name" class="field">
      <label :for="`${uid}-${area.name}`">{{ area.label }}</label>
      <textarea
        :id="`${uid}-${area.name}`"
        v-model="entry[area.name]"
        class="input"
        :rows="area.rows"
        :placeholder="placeholders[area.name]"
        :aria-invalid="!!errors[area.name]"
        :aria-describedby="errors[area.name] ? `${uid}-${area.name}-error` : undefined"
      />
      <p v-if="errors[area.name]" :id="`${uid}-${area.name}-error`" class="error">{{ errors[area.name] }}</p>
    </div>
  </fieldset>
</template>

<style scoped>
.entry {
  display: grid;
  gap: 16px;
  min-width: 0;
  padding: clamp(16px, 3vw, 24px);
}

.entry__top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.entry__name {
  flex: 1 1 200px;
  min-width: 0;
  font-weight: 700;
}

.entry__remove {
  color: var(--danger);
}

.entry__lines {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 220px), 1fr));
  align-items: start;
  gap: 16px;
}

/* Phones: the name on its own line, the buttons together below it */
@media (max-width: 559px) {
  .entry__name {
    flex-basis: 100%;
  }
}

textarea.input {
  resize: vertical;
}

.input[aria-invalid='true'] {
  border-color: var(--danger);
}

.error {
  font-size: 0.875rem;
}
</style>
