<script setup lang="ts">
// The private dashboard. Loaded only in the browser (see routeRules in nuxt.config.ts); the API behind it is backend-laravel/.
import { TIMELINE_KINDS, type Timelines } from '~/utils/timeline'
import { adminSections, adminText as text, type AdminSection } from '~/data/admin'

definePageMeta({ layout: 'admin' })
useSeoMeta({ title: `${text.title} · Rak Smey`, robots: 'noindex, nofollow' })

const { status, check, logOut } = useAdmin()
// The open section is in the address (?section=experience), so refresh and Back work
const route = useRoute()
const renamed: Record<string, AdminSection> = { home: 'profile', bots: 'btc', tools: 'availability' } // old links
const active = computed<AdminSection>(() => {
  const section = String(route.query.section)
  return renamed[section] ?? adminSections.find((s) => s === section) ?? 'overview'
})
const layout = computed(() => {
  if (active.value === 'btc' || active.value === 'gold') return 'bot'
  if (active.value === 'paper') return 'paper'
  return active.value === 'overview' || active.value === 'media' ? 'cards' : 'form'
})
const botMarkets = { btc: 'BTCUSD', gold: 'XAUUSD' } as const
const dirty = reactive<Record<AdminSection, boolean>>(Object.fromEntries(adminSections.map(key => [key, false])) as Record<AdminSection, boolean>)
const hasChanges = computed(() => Object.values(dirty).some(Boolean))

const timelines = ref<Timelines | null>(null)
const loadError = ref('')

watch(status, async (now) => {
  // Logged out on purpose: forget everything. Expired: keep unsaved work until the next login.
  if (now === 'out') {
    timelines.value = null
    for (const key of adminSections) dirty[key] = false
  }
  if (now !== 'in' || timelines.value) return
  try {
    loadError.value = ''
    timelines.value = await fetchTimelines(true)
  } catch {
    loadError.value = text.editor.loadError
  }
}, { immediate: true })

const { ask } = useConfirm()
const mayLeave = async () => !hasChanges.value || ask(text.leave)
onBeforeRouteLeave(mayLeave)

// Closing or refreshing the tab: browsers only allow their own popup here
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
  if (!(await mayLeave())) return
  try {
    await logOut()
  } catch (err) {
    toast.show(adminError(err))
  }
}
</script>

<template>
  <AdminShellSkeleton v-if="status === 'checking'" :layout="layout" />
  <AdminLogin v-else-if="status !== 'in'" />

  <!-- Hidden, not removed, when the login expires: unsaved work stays -->
  <div v-show="status === 'in'" class="dashboard">
    <AdminSidebar :active="active" :unsaved="dirty" @log-out="onLogOut" />

    <div class="content">
      <header class="head">
        <h1 class="head__title">{{ text.sections[active].title }}</h1>
        <p class="muted">{{ text.sections[active].intro }}</p>
      </header>

      <CatalogEditor v-if="status === 'in' || status === 'expired'" :active="active" :dirty="dirty" />
      <PaperDashboard v-if="status === 'in' && active === 'paper'" />
      <template v-if="status === 'in' || status === 'expired'">
        <SignalBots v-for="(market, key) in botMarkets" v-show="active === key" :key="key" v-model:dirty="dirty[key]" :market="market" :open="active === key" />
      </template>
      <p v-if="loadError && ['overview','experience','education'].includes(active)" class="error" role="alert">{{ loadError }}</p>
      <AdminSkeleton v-if="!timelines && !loadError && ['overview','experience','education'].includes(active)" :layout="layout" />
      <template v-if="timelines">
        <AdminOverview v-if="active === 'overview'" :timelines="timelines" />
        <TimelineEditor
          v-for="kind in TIMELINE_KINDS"
          v-show="active === kind"
          :key="kind"
          v-model:dirty="dirty[kind]"
          :kind="kind"
          :saved="timelines[kind]"
          @saved="timelines[kind] = $event"
        />
      </template>
    </div>
  </div>
</template>

<style scoped>
.content {
  width: 100%;
  min-width: 0;
  padding: 28px var(--gutter) 0;
}

.head {
  display: grid;
  gap: 6px;
  margin-bottom: 28px;
}

.head__title {
  font-size: clamp(1.4rem, 4vw, 1.9rem);
}

@media (min-width: 900px) {
  .dashboard {
    display: grid;
    grid-template-columns: 256px minmax(0, 1fr);
    align-items: start;
  }

  .content {
    padding: 40px clamp(24px, 4vw, 56px) 0;
  }
}
</style>
