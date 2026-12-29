<script setup lang="ts">
import { adminText } from '~/data/admin'

// scope: the content type (profile, project…) or the group these fields are in (socials, stats…)
const props = defineProps<{ fields: Record<string, any>; scope: string }>()
const hint = (key: string) => adminText.placeholders[`${props.scope}.${key}`] ?? adminText.placeholders.other
const names: Record<string, string> = {
  name: 'Name', role: 'Role', soft: 'Muted headline', intro: 'Introduction', primary: 'Primary button', secondary: 'Secondary button',
  primaryLink: 'Primary link', secondaryLink: 'Secondary link', cvLabel: 'CV button', bio: 'Biography',
  repo: 'Source code URL', url: 'Project URL', href: 'Link', to: 'Destination', value: 'Value (blank for automatic)',
}
const longText = ['body','challenge','solution','result','intro','description','summary']
const label = (key: string) => names[key] || key.replaceAll('/', ' · ').replace(/([A-Z])/g, ' $1').replace(/^./, c => c.toUpperCase())
const keys = computed(() => {
  const order = ['name','role','availability','email','headline','soft','intro','primary','primaryLink','secondary','secondaryLink','stats','bio','cvLabel','socials','title','year','type','date','summary','description','tags','url','repo','caseStudy','sections','body','points','links','label','value','labels']
  return Object.keys(props.fields).filter(key => !['icon','id'].includes(key)).sort((a,b) =>
    (order.includes(a) ? order.indexOf(a) : 100) - (order.includes(b) ? order.indexOf(b) : 100))
})
function add(key: string) {
  const templates: Record<string, unknown> = {
    nav: { label: '', to: '/', hideOnSmall: false }, links: { label: '', href: '' },
    socials: { label: '', href: '' }, sections: { id: 'part-' + Date.now(), title: '', body: '', points: [], links: [] },
  }
  props.fields[key].push(templates[key] ?? '')
}
function move(list: unknown[], index: number, step: number) {
  list.splice(index + step, 0, ...list.splice(index, 1))
}
</script>

<template>
  <div class="fields">
    <template v-for="key in keys" :key="key">
      <fieldset v-if="Array.isArray(fields[key])">
        <legend>{{ label(key) }}</legend>
        <div v-for="(item, i) in fields[key]" :key="item?.id ?? i" class="item">
          <ContentFields v-if="typeof item === 'object'" :fields="item" :scope="key" />
          <textarea v-else-if="key === 'bio' || key === 'points'" v-model="fields[key][i]" class="input" rows="3" :placeholder="hint(key)" :aria-label="label(key)" />
          <input v-else v-model="fields[key][i]" class="input" :placeholder="hint(key)" :aria-label="label(key)" />
          <div v-if="key !== 'stats'" class="controls">
            <button type="button" class="btn btn--small" :disabled="!i" aria-label="Move up" @click="move(fields[key], i, -1)">↑</button>
            <button type="button" class="btn btn--small" :disabled="i === fields[key].length - 1" aria-label="Move down" @click="move(fields[key], i, 1)">↓</button>
            <button type="button" class="btn btn--small" @click="fields[key].splice(i, 1)">Remove</button>
          </div>
        </div>
        <button v-if="key !== 'stats'" type="button" class="btn btn--small" @click="add(key)">+ Add item</button>
      </fieldset>
      <details v-else-if="fields[key] && typeof fields[key] === 'object'" :open="key !== 'labels'">
        <summary>{{ label(key) }}</summary>
        <ContentFields :fields="fields[key]" :scope="key" />
      </details>
      <label v-else-if="typeof fields[key] === 'boolean'" class="wide"><input v-model="fields[key]" type="checkbox" /> {{ label(key) }}</label>
      <label v-else :class="{ wide: longText.includes(key) }">{{ label(key) }}
        <select v-if="key === 'type'" v-model="fields[key]" class="input">
          <option v-for="type in ['tip','news','roadmap']" :key="type" :value="type">{{ label(type) }}</option>
        </select>
        <textarea v-else-if="longText.includes(key)" v-model="fields[key]" rows="4" class="input" :placeholder="hint(key)" />
        <input v-else v-model="fields[key]" class="input" :placeholder="hint(key)" :type="key === 'year' ? 'number' : key === 'date' ? 'date' : key === 'email' && fields.socials ? 'email' : 'text'" />
      </label>
    </template>
  </div>
</template>

<style scoped>
.fields, fieldset, .item { display: grid; min-width: 0; gap: 14px; }
fieldset { border: 1px solid var(--line); padding: 14px; border-radius: 14px; }
legend, summary { font-weight: 600; padding: 6px; }
summary { cursor: pointer; }
.item { padding-bottom: 12px; border-bottom: 1px solid var(--line); }
.controls { display: flex; flex-wrap: wrap; gap: 6px; }
button { justify-self: start; }
.input { margin-top: 5px; }
/* Short fields sit two in a row; long text and groups take the full row */
@media (min-width: 700px) {
  .fields { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px 20px; align-items: start; }
  .fields > fieldset, .fields > details, .wide { grid-column: 1 / -1; }
}
</style>
