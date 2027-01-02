<script setup lang="ts">
// Edits one list (experience or education). Nothing changes on the site until "Save changes".
import { validateTimeline, type TimelineEntry, type TimelineErrors, type TimelineKind } from '~/utils/timeline'
import { adminText } from '~/data/admin'
import type { EntryDraft } from './TimelineEntryFields.vue'

const props = defineProps<{ kind: TimelineKind; saved: TimelineEntry[] }>()
const dirty = defineModel<boolean>('dirty', { default: false })
const emit = defineEmits<{ saved: [entries: TimelineEntry[]] }>()

const text = adminText.editor
const toast = useToast()
const { ask } = useConfirm()
const { status } = useAdmin()

let nextId = 0
const toDraft = (entry?: TimelineEntry): EntryDraft => ({
  id: nextId++,
  slug: entry?.slug,
  isPublic: entry?.isPublic ?? true,
  period: entry?.period ?? '',
  title: entry?.title ?? '',
  place: entry?.place ?? '',
  description: entry?.description ?? '',
  highlights: entry?.highlights?.join('\n') ?? '',
})
const toEntries = (list: EntryDraft[]) => list.map(({ id: _id, highlights, ...rest }) => ({ ...rest, highlights: highlights.split('\n') }))

const lastSaved = ref(props.saved)
const drafts = ref<EntryDraft[]>(props.saved.map(toDraft))
const errors = ref<TimelineErrors>({})
const message = ref('')
const saving = ref(false)
const root = ref<HTMLElement | null>(null)

const snapshot = (list: EntryDraft[]) => JSON.stringify(toEntries(list))
watch(
  [drafts, lastSaved],
  () => (dirty.value = snapshot(drafts.value) !== snapshot(lastSaved.value.map(toDraft))),
  { deep: true },
)

function errorsOf(index: number) {
  const found = Object.entries(errors.value).filter(([key]) => key.startsWith(`${index}.`))
  return Object.fromEntries(found.map(([key, value]) => [key.slice(key.indexOf('.') + 1), value]))
}

// Error messages point to entry numbers, so they no longer fit once the list itself changes
function changeList(change: (list: EntryDraft[]) => void) {
  errors.value = {}
  message.value = ''
  change(drafts.value)
}

async function add() {
  changeList((list) => list.unshift(toDraft()))
  await nextTick()
  root.value?.querySelector<HTMLElement>('fieldset input')?.focus()
}

function move(index: number, step: -1 | 1) {
  changeList((list) => list.splice(index + step, 0, ...list.splice(index, 1)))
}

async function remove(index: number) {
  if (await ask(text.confirmRemove(drafts.value[index]?.title || text.newEntry))) changeList((list) => list.splice(index, 1))
}

async function undo() {
  if (!(await ask(text.confirmUndo))) return
  changeList(() => (drafts.value = lastSaved.value.map(toDraft)))
}

async function showErrors(found: TimelineErrors) {
  errors.value = found
  message.value = found.list ?? text.checkFields
  await nextTick()
  root.value?.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus()
}

async function save() {
  message.value = ''
  errors.value = {}
  const checked = validateTimeline(toEntries(drafts.value))
  if (Object.keys(checked.errors).length) return showErrors(checked.errors)

  saving.value = true
  try {
    const { entries } = await adminFetch<{ entries: TimelineEntry[] }>(`timeline/${props.kind}`, {
      method: 'PUT',
      body: { entries: checked.entries },
    })
    lastSaved.value = entries
    emit('saved', entries)
    drafts.value = entries.map(toDraft)
    toast.show(text.saved)
  } catch (err) {
    const e = apiError(err)
    if (e.status === 401 || e.status === 419) status.value = 'expired'
    else if (e.errors) await showErrors(fieldErrors(e.errors))
    else message.value = adminError(err)
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <form ref="root" class="editor" novalidate @submit.prevent="save">
    <button type="button" class="btn editor__add" :disabled="saving" @click="add">+ {{ text.add }}</button>
    <p v-if="!drafts.length" class="muted">{{ text.empty }}</p>

    <!-- Locked while saving, so nothing typed in that moment gets lost -->
    <fieldset class="editor__list" :disabled="saving">
      <TimelineEntryFields
        v-for="(draft, i) in drafts"
        :key="draft.id"
        v-model="drafts[i]!"
        :kind="kind"
        :errors="errorsOf(i)"
        :first="i === 0"
        :last="i === drafts.length - 1"
        @move="move(i, $event)"
        @remove="remove(i)"
      />
    </fieldset>

    <div class="editor__bar">
      <p v-if="message" class="error editor__message" role="alert">{{ message }}</p>
      <p v-else-if="dirty" class="muted editor__message">{{ text.unsaved }}</p>
      <button v-if="dirty" type="button" class="btn" :disabled="saving" @click="undo">{{ text.undo }}</button>
      <button type="submit" class="btn btn--primary" :disabled="saving || !dirty">{{ saving ? text.saving : text.save }}</button>
    </div>
  </form>
</template>

<style scoped>
.editor {
  display: grid;
  gap: 16px;
}

.editor__add {
  justify-self: start;
}

.editor__list {
  display: grid;
  gap: 16px;
  min-width: 0;
  padding: 0;
  border: 0;
}

/* Always in reach, however long the list is */
.editor__bar {
  position: sticky;
  bottom: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  padding-block: 16px calc(16px + env(safe-area-inset-bottom));
  border-top: 1px solid var(--line);
  background: var(--bg);
}

/* Message on the left, buttons on the right */
.editor__message {
  margin-right: auto;
}
</style>
