<script setup lang="ts" generic="T extends string">
// Tab buttons. Each panel needs id="panel-<key>", role="tabpanel" and aria-labelledby="tab-<key>".
const props = defineProps<{ tabs: { key: T; label: string }[]; label: string }>()
const active = defineModel<T>({ required: true })
const list = useTemplateRef<HTMLElement>('list')

// Arrow keys, Home and End move between tabs
function onKey(e: KeyboardEvent) {
  const last = props.tabs.length - 1
  const now = props.tabs.findIndex((tab) => tab.key === active.value)
  const next = { ArrowRight: now === last ? 0 : now + 1, ArrowLeft: now ? now - 1 : last, Home: 0, End: last }[e.key]
  if (next === undefined) return
  e.preventDefault()
  active.value = props.tabs[next]!.key
  list.value?.querySelectorAll('button')[next]?.focus()
}
</script>

<template>
  <div ref="list" class="tabs" role="tablist" :aria-label="label" @keydown="onKey">
    <button
      v-for="tab in tabs"
      :id="`tab-${tab.key}`"
      :key="tab.key"
      type="button"
      role="tab"
      class="tab"
      :aria-selected="active === tab.key"
      :aria-controls="`panel-${tab.key}`"
      :tabindex="active === tab.key ? 0 : -1"
      @click="active = tab.key"
    >
      {{ tab.label }}
    </button>
  </div>
</template>

<style scoped>
.tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 24px;
  border-bottom: 1px solid var(--line);
}

.tab {
  min-height: 44px;
  margin-bottom: -1px;
  padding: 0 2px;
  border: 0;
  border-bottom: 2px solid transparent;
  background: none;
  color: var(--muted);
  font: inherit;
  font-weight: 600;
}

.tab:hover,
.tab[aria-selected='true'] {
  color: var(--fg);
}

.tab[aria-selected='true'] {
  border-bottom-color: var(--accent);
}
</style>
