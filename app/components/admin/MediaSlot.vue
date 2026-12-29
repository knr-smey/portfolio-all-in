<script setup lang="ts">
// The files of one place (portrait, cover, gallery…): image on the left, its fields on the right
import { adminText } from '~/data/admin'

const props = defineProps<{ name: string; label: string; kind: string; items: Placement[]; assets: LibraryAsset[] }>()
const emit = defineEmits<{ attach: [id: number]; upload: [event: Event]; earlier: [item: Placement]; detach: [item: Placement] }>()
const pdf = computed(() => props.name === 'cv')
const gallery = computed(() => props.name === 'gallery')
// A gallery has one row per image; other places always have one row, even when empty
const rows = computed<(Placement | undefined)[]>(() => gallery.value ? props.items : [props.items[0]])
const picker = computed(() => ({ label: props.label, pdf: pdf.value, assets: props.assets }))
</script>

<template>
  <h2>{{ label }}</h2>
  <div v-for="(item, i) in rows" :key="i" class="row" :class="{ 'row--image': !pdf }">
    <div v-if="!pdf" class="preview">
      <img v-if="item" :src="item.url" :alt="item.alt" />
      <span v-else class="muted">{{ adminText.noImage }}</span>
    </div>
    <div class="controls">
      <template v-if="item">
        <a v-if="pdf" :href="item.url">Download CV</a>
        <label v-else>Alternative text<input v-model="item.alt" class="input" :placeholder="name === 'portrait' ? adminText.placeholders.alt : adminText.placeholders.altOther" /></label>
        <label v-if="name === 'cover' && kind === 'project'">Cover position
          <select v-model="item.crop" class="input">
            <option v-for="pos in ['left top','center','right top','center top','center bottom']" :key="pos">{{ pos }}</option>
          </select>
        </label>
      </template>
      <MediaPicker v-if="!gallery" v-bind="picker" @attach="emit('attach', $event)" @upload="emit('upload', $event)" />
      <div v-if="item" class="actions">
        <button v-if="i" type="button" class="btn btn--small" @click="emit('earlier', item)">Move up</button>
        <button type="button" class="btn btn--small" @click="emit('detach', item)">Detach</button>
      </div>
    </div>
  </div>
  <MediaPicker v-if="gallery" v-bind="picker" @attach="emit('attach', $event)" @upload="emit('upload', $event)" />
</template>

<style scoped>
h2 { font-size: 1.1rem; }
h2::first-letter { text-transform: uppercase; }
.row { display: grid; gap: 16px 24px; min-width: 0; align-items: start; }
.controls { display: grid; gap: 14px; min-width: 0; }
.controls .input { margin-top: 5px; }
.actions { display: flex; flex-wrap: wrap; gap: 10px; }
.preview {
  display: grid;
  place-items: center;
  height: 260px;
  padding: 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  background: var(--bg);
}
.preview img { width: 100%; height: 100%; min-height: 0; object-fit: contain; }

/* Phones: image on top. Wider: image left, fields right */
@media (min-width: 700px) {
  .row--image { grid-template-columns: minmax(180px, 280px) minmax(0, 1fr); }
}
</style>
