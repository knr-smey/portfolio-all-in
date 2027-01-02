<script setup lang="ts">
import { adminText, isToolSection, type AdminSection } from '~/data/admin'

const props = defineProps<{ active: AdminSection; dirty: Record<AdminSection, boolean> }>()
const kinds: Partial<Record<AdminSection, string>> = {
  profile: 'profile', site: 'site', pages: 'page', skills: 'skill_group', technology: 'technology',
  projects: 'project', posts: 'post',
}
const kind = computed(() => isToolSection(props.active) ? 'tool' : kinds[props.active])
const entries = ref<CatalogEntry[]>([])
const assets = ref<LibraryAsset[]>([])
const slots = ref<Record<string,string[]>>({})
const drafts = reactive<Partial<Record<AdminSection, CatalogEntry>>>({})
const draft = computed(() => drafts[props.active])
const options = computed(() => entries.value.filter(row => row.kind === kind.value
  && (row.kind !== 'tool' || row.slug === props.active)))
const busy = ref(false)
const loaded = ref(false)
const error = ref('')
const toast = useToast()
const { ask } = useConfirm()
const { status } = useAdmin()
const creatable = computed(() => ['project','post','skill_group','technology'].includes(kind.value ?? ''))
const singleton = computed(() => ['profile','page','site'].includes(kind.value ?? ''))
const title = (row: CatalogEntry) => row.kind === 'page' ? row.slug : row.data.title || row.data.name || row.slug
const copy = <T,>(value: T): T => JSON.parse(JSON.stringify(value))

function select(row?: CatalogEntry) {
  if (!row) {
    delete drafts[props.active]
    props.dirty[props.active] = false
  }
  else drafts[props.active] = copy(row)
  error.value = ''
}
watch([() => props.active, entries], () => {
  if (!draft.value) select(options.value[0])
})
watchEffect(() => {
  for (const [key, row] of Object.entries(drafts)) {
    const original = entries.value.find(e => e.id === row.id)
    props.dirty[key as AdminSection] = JSON.stringify(original) !== JSON.stringify(row)
  }
})
async function choose(id: number) {
  if (props.dirty[props.active] && !(await ask(adminText.leave))) return
  select(options.value.find(row => row.id === id))
}
async function create() {
  if (props.dirty[props.active] && !(await ask(adminText.leave))) return
  const templates: Record<string, CatalogEntry['data']> = {
    skill_group: { title: '', skills: [''] }, technology: { name: '', icon: null },
    project: { title: '', year: new Date().getFullYear(), summary: '', url: '', repo: '', tags: [], caseStudy: { challenge: '', solution: '', result: '' } },
    post: { title: '', type: 'tip', date: new Date().toISOString().slice(0,10), summary: '', sections: [{ id: 'part-1', title: '', body: '', points: [], links: [] }] },
  }
  select({ kind: kind.value!, slug: '', position: options.value.length, isPublic: false, data: templates[kind.value!]!, media: [] })
}
async function run(action: () => Promise<void>) {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try { await action() }
  catch (err) {
    if ([401,419].includes(apiError(err).status ?? 0)) status.value = 'expired'
    error.value = adminError(err)
  } finally { busy.value = false }
}
async function library() {
  assets.value = await adminFetch<LibraryAsset[]>('media')
}
async function load() {
  const result = await adminFetch<{entries: CatalogEntry[]; slots: Record<string,string[]>}>('content')
  slots.value = result.slots
  entries.value = result.entries
  await library()
  loaded.value = true
}
onMounted(() => run(load))

const registeredTools = computed(() => entries.value.filter(row => row.kind === 'tool'))
function toggleTool(row: CatalogEntry) {
  run(async () => {
    const { isPublic } = await adminFetch<{ isPublic: boolean }>(`tools/${row.id}/visibility`, {
      method: 'PUT', body: { isPublic: !row.isPublic },
    })
    row.isPublic = isPublic
    const editor = isToolSection(row.slug) && drafts[row.slug]
    if (editor) editor.isPublic = isPublic
    toast.show(`${title(row)} turned ${isPublic ? 'on' : 'off'}.`)
  })
}

function save() {
  const key = props.active
  const row = draft.value!
  run(async () => {
    const valid = placements.value.map(p => p.slot)
    const { id } = await adminFetch<{id: number}>(row.id ? 'content/' + row.id : 'content', {
      method: row.id ? 'PUT' : 'POST', body: { ...row, media: row.media.filter(m => valid.includes(m.slot)) },
    })
    await load()
    drafts[key] = copy(entries.value.find(item => item.id === id)!)
    toast.show('Changes saved.')
  })
}
async function remove() {
  const key = props.active
  const row = draft.value!
  if (!(await ask(adminText.confirmDelete(title(row))))) return
  run(async () => {
    await adminFetch('content/' + row.id, { method: 'DELETE' })
    delete drafts[key]
    props.dirty[key] = false
    await load()
    toast.show('Entry removed.')
  })
}
async function removeFile(asset: LibraryAsset) {
  if (!(await ask(adminText.confirmFile(asset.name)))) return
  run(async () => {
    await adminFetch('media/' + asset.id, { method: 'DELETE' })
    await library()
  })
}
const placements = computed(() => {
  const fields = (slots.value[kind.value ?? ''] ?? []).map(slot => ({ slot, label: slot.replace('-', ' ') }))
  if (kind.value === 'post') {
    for (const section of draft.value?.data.sections ?? []) fields.push({slot: 'section-' + section.id, label: section.title || 'Section image'})
  }
  return fields
})
// Only the profile is split into tabs. Hidden tabs stay in the form, so one Save covers all of them.
type ProfileTab = 'main' | 'portrait' | 'cv'
const tab = ref<ProfileTab>('main')
const profileTabs = (['main', 'portrait', 'cv'] as const).map(key => ({ key, label: adminText.profileTabs[key] }))
const tabbed = computed(() => kind.value === 'profile')
const panel = (key: string) => tabbed.value ? { id: 'panel-' + key, role: 'tabpanel', 'aria-labelledby': 'tab-' + key } : {}
// The browser can't point at a wrong field in a hidden tab, so open that tab first
function showInvalid(event: Event) {
  const id = (event.target as HTMLElement).closest('[role="tabpanel"]')?.id
  if (id) tab.value = id.replace('panel-', '') as ProfileTab
}
function attach(row: CatalogEntry, slot: string, id: number) {
  const asset = assets.value.find(item => item.id === id)
  if (!asset) return
  if (slot !== 'gallery') row.media = row.media.filter(item => item.slot !== slot)
  row.media.push({ asset: id, slot, url: asset.url, alt: '' })
}
const imagePath = ref('')
function registerImage() {
  run(async () => {
    await adminFetch('media', {method: 'POST', body: { url: imagePath.value }})
    await library()
    imagePath.value = ''
    toast.show('Image added to the library.')
  })
}
function upload(event: Event, slot?: string) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  const row = draft.value
  if (!file) return
  const body = new FormData()
  body.append('file', file)
  input.value = ''
  run(async () => {
    const { id } = await adminFetch<{id:number}>('media', {method:'POST', body})
    await library()
    if (row && slot) attach(row, slot, id)
    toast.show('File uploaded.')
  })
}
function earlier(item: Placement) {
  const list = draft.value!.media
  const i = list.indexOf(item)
  const previous = list.slice(0,i).map(m => m.slot).lastIndexOf('gallery')
  if (previous >= 0) list.splice(previous, 0, ...list.splice(i,1))
}
</script>

<template>
  <div v-if="kind || active === 'media' || active === 'availability'" class="editor">
    <AdminSkeleton v-if="!loaded && !error" :layout="active === 'media' ? 'cards' : 'form'" />
    <p v-else-if="busy && active !== 'availability'" role="status">Working…</p>
    <p v-if="error && !entries.length" class="error">{{ error }} <button class="btn" @click="run(load)">Retry</button></p>
    <template v-if="active === 'availability'">
      <p v-if="error && entries.length" role="alert" class="error">{{ error }}</p>
      <div v-if="entries.length" class="card">
        <strong>{{ registeredTools.filter(tool => tool.isPublic).length }} of {{ registeredTools.length }} tools enabled</strong>
        <div v-for="tool in registeredTools" :key="tool.id" class="tool-row">
          <ToolIcon :name="tool.data.icon" />
          <div><NuxtLink :to="{ path: '/admin', query: { section: tool.slug } }"><strong>{{ title(tool) }}</strong></NuxtLink><p class="muted">/tools/{{ tool.slug }}</p></div>
          <button type="button" role="switch" :aria-label="title(tool)" :aria-checked="tool.isPublic"
            :disabled="busy" @click="toggleTool(tool)">
            {{ tool.isPublic ? 'On' : 'Off' }} <span aria-hidden="true" />
          </button>
        </div>
      </div>
    </template>
    <template v-else-if="active === 'media' && (loaded || error)">
      <label class="card">Upload a JPEG, PNG, WebP or PDF up to 8 MB
        <input type="file" accept="image/jpeg,image/png,image/webp,application/pdf" :disabled="busy" @change="upload($event)" />
      </label>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <form class="card" @submit.prevent="registerImage">
        <label>Existing image path or HTTPS URL<input v-model.trim="imagePath" class="input" placeholder="/images/portrait.webp" required /></label>
        <button class="btn" :disabled="busy">Add image to library</button>
      </form>
      <div class="library">
        <article v-for="asset in assets" :key="asset.id" class="card">
          <img v-if="!asset.pdf" loading="lazy" :src="asset.url" alt="" />
          <a :href="asset.url" target="_blank" rel="noopener">{{ asset.name }}</a>
          <small v-for="use in asset.uses" :key="use.slug + use.slot" class="muted">{{ use.kind }} / {{ use.slug }} · {{ use.slot }}</small>
          <button v-if="!asset.uses.length" class="btn btn--small" :disabled="busy" @click="removeFile(asset)">Remove unused file</button>
        </article>
      </div>
    </template>
    <template v-else-if="loaded && entries.length">
      <p v-if="kind === 'tool' && !draft" role="alert">This tool is missing from the catalog.</p>
      <AdminTabs v-if="tabbed" v-model="tab" :tabs="profileTabs" :label="adminText.profileTabs.label" />
      <div v-if="options.length > 1 || creatable" class="actions">
        <select :key="draft?.id ?? 'new'" class="input" aria-label="Choose entry" :value="draft?.id ?? 0" :disabled="busy" @change="choose(Number(($event.target as HTMLSelectElement).value)); ($event.target as HTMLSelectElement).value = String(draft?.id ?? 0)">
          <option v-if="!draft?.id" :value="0">New entry</option>
          <option v-for="row in options" :key="row.id" :value="row.id">{{ title(row) }}{{ row.isPublic ? '' : ' (hidden)' }}</option>
        </select>
        <button v-if="creatable" class="btn" :disabled="busy" @click="create">+ Add entry</button>
      </div>
      <form v-if="draft" :key="active + draft.id" @submit.prevent="save" @invalid.capture="showInvalid">
        <div v-show="!tabbed || tab === 'main'" v-bind="panel('main')">
          <fieldset class="card" :disabled="busy">
            <p v-if="kind === 'tool'" class="muted">
              {{ draft.isPublic ? 'Enabled' : 'Disabled' }} · /tools/{{ draft.slug }} ·
              <NuxtLink to="/admin?section=availability">Tool management</NuxtLink>
            </p>
            <p v-if="draft.id && ['project','post'].includes(draft.kind)" class="muted">
              /{{ draft.kind === 'project' ? 'work' : 'share' }}/{{ draft.slug }}
            </p>
            <label v-if="!draft.id">Unique slug (lowercase words with hyphens)<input v-model="draft.slug" class="input" :placeholder="adminText.placeholders.slug" required pattern="[a-z0-9]+(-[a-z0-9]+)*" /></label>
            <template v-if="!singleton">
              <label v-if="kind !== 'tool'"><input v-model="draft.isPublic" type="checkbox" /> Show on public site</label>
              <label v-if="kind !== 'post'">Position (lowest first)<input v-model.number="draft.position" type="number" class="input" min="0" required /></label>
            </template>
            <p v-if="kind === 'profile'" class="muted">Leave availability blank to hide it. Empty statistic values use automatic counts. Upload a portrait in the Portrait tab or add an image URL in Media library.</p>
            <ContentFields :fields="draft.data" :scope="draft.kind" />
          </fieldset>
        </div>
        <div v-for="field in placements" v-show="!tabbed || tab === field.slot" :key="field.slot" v-bind="panel(field.slot)">
          <fieldset class="card" :disabled="busy">
            <MediaSlot
              :name="field.slot"
              :label="field.label"
              :kind="draft.kind"
              :items="draft.media.filter(m => m.slot === field.slot)"
              :assets="assets"
              @attach="attach(draft, field.slot, $event)"
              @upload="upload($event, field.slot)"
              @earlier="earlier"
              @detach="draft.media.splice(draft.media.indexOf($event), 1)"
            />
          </fieldset>
        </div>
        <div class="bar">
          <p v-if="error" role="alert" class="error">{{ error }}</p>
          <div class="actions">
            <button v-if="creatable && draft.id" type="button" class="btn delete" :disabled="busy" @click="remove">Delete</button>
            <button type="button" class="btn" :disabled="busy || !dirty[active]" @click="select(options.find(r => r.id === draft?.id) ?? options[0])">Discard changes</button>
            <button class="btn btn--primary" :disabled="busy || !dirty[active]">Save changes</button>
          </div>
        </div>
      </form>
    </template>
  </div>
</template>

<style scoped>
.tool-row { display: flex; align-items: center; gap: 14px; padding-block: 18px; border-top: 1px solid var(--line); }
.tool-row div { min-width: 0; overflow-wrap: anywhere; }
.tool-row button { display: flex; align-items: center; gap: 10px; margin-left: auto; min-height: 44px; }
.tool-row span { width: 44px; padding: 3px; border-radius: 20px; background: var(--muted); }
.tool-row span::before { content: ''; display: block; width: 18px; height: 18px; border-radius: 50%; background: var(--bg); }
.tool-row [aria-checked="true"] span { background: var(--accent); }
.tool-row [aria-checked="true"] span::before { transform: translateX(20px); }
.editor, form, .card, .bar { display: grid; gap: 16px; min-width: 0; grid-template-columns: minmax(0,1fr); }
.editor { padding-bottom: 40px; }
.card { padding: clamp(14px, 3vw, 24px); overflow-wrap: anywhere; align-content: start; }
.library { display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(min(220px, 100%),1fr)); }
img { height: 128px; width: 100%; object-fit: contain; }
.actions { display: flex; flex-wrap: wrap; gap: 10px; }
/* Delete on the left, Discard and Save on the right */
.bar .actions { justify-content: flex-end; }
.delete { margin-right: auto; }
.actions select { flex: 1 1 220px; min-width: 0; }
input, select { max-width: 100%; }
.bar { position: sticky; bottom: 0; background: var(--bg); padding: 14px 0; border-top: 1px solid var(--line); }
</style>
