<script setup lang="ts">
// Pick a file from the library or upload a new one
defineProps<{ label: string; pdf: boolean; assets: LibraryAsset[] }>()
const emit = defineEmits<{ attach: [id: number]; upload: [event: Event] }>()

function onPick(event: Event) {
  const select = event.target as HTMLSelectElement
  emit('attach', Number(select.value))
  select.value = ''
}
</script>

<template>
  <div class="picker">
    <select class="input" :aria-label="'Choose ' + label" @change="onPick">
      <option value="">Choose from library…</option>
      <option v-for="asset in assets.filter(a => a.pdf === pdf)" :key="asset.id" :value="asset.id">#{{ asset.id }} · {{ asset.name }}</option>
    </select>
    <input class="file" type="file" :aria-label="'Upload ' + label" :accept="pdf ? 'application/pdf' : 'image/jpeg,image/webp,image/png'" @change="emit('upload', $event)" />
  </div>
</template>

<style scoped>
.picker { display: grid; gap: 14px; min-width: 0; }
.file { max-width: 100%; color: var(--muted); }
.file::file-selector-button {
  min-height: 40px;
  margin-right: 12px;
  padding: 0 18px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: transparent;
  color: var(--fg);
  font: inherit;
  font-weight: 600;
}
.file:hover::file-selector-button { border-color: var(--muted); }
</style>
