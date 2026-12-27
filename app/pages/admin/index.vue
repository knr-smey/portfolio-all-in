<script setup lang="ts">
// The private dashboard. Loaded only in the browser (see routeRules in nuxt.config.ts).
import { TIMELINE_KINDS, type TimelineKind, type Timelines } from '#shared/utils/timeline'
import { adminText as text } from '~/data/admin'

definePageMeta({ layout: 'tool' })
useSeoMeta({ title: `${text.title} · Rak Smey`, robots: 'noindex, nofollow' })

const { status, check, logOut } = useAdmin()
const active = ref<TimelineKind>('experience')
const dirty = reactive<Record<TimelineKind, boolean>>({ experience: false, education: false })
const hasChanges = computed(() => Object.values(dirty).some(Boolean))

const timelines = ref<Timelines | null>(null)
const loadError = ref('')

watch(status, async (now) => {
  // Logged out on purpose: forget everything. Expired: keep unsaved work until the next login.
  if (now === 'out') {
    timelines.value = null
    Object.assign(dirty, { experience: false, education: false })
  }
  if (now !== 'in' || timelines.value) return
  try {
    loadError.value = ''
    timelines.value = await $fetch<Timelines>('/api/timeline')
  } catch {
    loadError.value = text.editor.loadError
  }
}, { immediate: true })

const mayLeave = () => !hasChanges.value || window.confirm(text.leave)
onBeforeRouteLeave(mayLeave)

function onUnload(e: BeforeUnloadEvent) {
  if (hasChanges.value) e.preventDefault()
}
onMounted(() => {
  check()
  window.addEventListener('beforeunload', onUnload)
})
onBeforeUnmount(() => window.removeEventListener('beforeunload', onUnload))

const toast = useToast()
async function onLogOut() {
  if (!mayLeave()) return
  try {
    await logOut()
  } catch (err) {
    toast.show(adminError(err))
  }
}
</script>

<template>
  <div class="container">
    <p v-if="status === 'checking'" class="muted loading" role="status">{{ text.loading }}</p>
    <AdminLogin v-if="status === 'out' || status === 'expired'" />

    <div v-show="status === 'in'">
      <header class="top">
        <h1 class="top__title">{{ text.title }}</h1>
        <NuxtLink to="/" class="btn btn--small">{{ text.viewSite }}</NuxtLink>
        <button type="button" class="btn btn--small" @click="onLogOut">{{ text.logOut }}</button>
      </header>

      <div class="tabs" role="group" :aria-label="text.tabsLabel">
        <button
          v-for="kind in TIMELINE_KINDS"
          :key="kind"
          type="button"
          class="btn btn--small"
          :class="{ 'btn--primary': active === kind }"
          :aria-pressed="active === kind"
          @click="active = kind"
        >
          {{ text.tabs[kind] }}<span v-if="dirty[kind]" :title="text.editor.unsaved"> •</span>
        </button>
      </div>

      <p v-if="loadError" class="error" role="alert">{{ loadError }}</p>
      <template v-if="timelines">
        <TimelineEditor
          v-for="kind in TIMELINE_KINDS"
          v-show="active === kind"
          :key="kind"
          v-model:dirty="dirty[kind]"
          :kind="kind"
          :saved="timelines[kind]"
        />
      </template>
    </div>
  </div>
</template>

<style scoped>
.loading {
  padding-top: 64px;
}

.top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  padding-block: 24px;
}

.top__title {
  flex: 1;
  font-size: clamp(1.3rem, 4vw, 1.8rem);
}

@media (max-width: 559px) {
  .top__title {
    flex-basis: 100%;
  }
}

.tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 24px;
}
</style>
