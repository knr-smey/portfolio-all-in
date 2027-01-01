<script setup lang="ts">
// Menu of the chart app and Trade Learn: a sidebar on wide screens, a bar at the bottom on phones.
import type { ChartView } from '~/data/tools/chart'
import { site } from '~/data/site'
const { text, language } = useChartLanguage()

// Trade Learn has its own pages
const props = defineProps<{ view: ChartView | 'learn' }>()

const route = useRoute()
const linkTo = (view: ChartView) => ({
  path: '/tools/chart',
  query: { ...(props.view === 'learn' ? {} : route.query), view: view === 'chart' ? undefined : view },
})

// Coming from the home page or the tools list, their links here go back to that same visit, so the
// page is where the visitor left it (scroll position). Otherwise they are normal links.
const router = useRouter()
let cameFrom = ''
let entry = 0 // place of the chart in the browser history; opening views adds more after it
onMounted(() => {
  const { back, position } = window.history.state ?? {}
  if (typeof back !== 'string' || typeof position !== 'number') return
  cameFrom = back.split(/[?#]/)[0]!
  entry = position
})
function leave(e: MouseEvent, path: string) {
  const newTab = e.metaKey || e.ctrlKey || e.shiftKey || e.altKey
  const steps = entry - 1 - Number(window.history.state?.position)
  if (newTab || cameFrom !== path || !(steps < 0)) return
  e.preventDefault()
  router.go(steps)
}
</script>

<template>
  <div class="sidebar" :lang="language">
    <NuxtLink to="/" class="brand" @click="leave($event, '/')" :aria-label="text.homeLabel(site.name)">
      <img src="/favicon.svg" alt="" width="34" height="34" />
      <span class="brand__name">{{ site.name }}<small>{{ text.tagline }}</small></span>
    </NuxtLink>

    <nav class="menu" :aria-label="text.menuLabel">
      <NuxtLink
        v-for="(label, key) in text.views"
        :key="key"
        :to="linkTo(key)"
        class="item"
        :class="{ 'is-on': view === key }"
        :aria-current="view === key ? 'page' : undefined"
      >
        <ChartViewIcon :name="key" />{{ label }}
      </NuxtLink>
      <NuxtLink to="/tools/trade-learn" class="item" :class="{ 'is-on': view === 'learn' }" :aria-current="view === 'learn' ? 'true' : undefined">
        <ChartViewIcon name="learn" />{{ text.learn }}
      </NuxtLink>
      <NuxtLink to="/tools" class="item item--back" @click="leave($event, '/tools')"><ChartViewIcon name="back" />{{ text.back }}</NuxtLink>
    </nav>
  </div>
</template>

<style scoped>
.sidebar {
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  width: 208px;
  border-right: 1px solid var(--line);
  background: var(--surface);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 64px;
  padding: 10px 16px;
  border-bottom: 1px solid var(--line);
  text-decoration: none;
}

.brand__name {
  font-family: var(--font-display);
  font-size: 0.9rem;
  font-weight: 600;
  line-height: 1.3;
}

small {
  display: block;
  font-family: var(--font-body);
  color: var(--muted);
  font-size: 0.75rem;
  font-weight: 400;
}

.menu {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 4px;
  padding: 10px;
}

.item {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 42px;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  color: var(--muted);
  font-size: 0.9rem;
  font-weight: 600;
  text-decoration: none;
}

.item:hover {
  color: var(--fg);
}

.item.is-on {
  background: var(--surface-2);
  color: var(--accent);
}

.item--back {
  margin-top: auto;
}

@media (max-width: 767px) {
  .sidebar {
    width: 100%;
    border-right: 0;
    border-top: 1px solid var(--line);
    padding-bottom: env(safe-area-inset-bottom);
  }

  .brand {
    display: none;
  }

  .menu {
    flex-direction: row;
    gap: 0;
    padding: 4px;
  }

  .item {
    flex: 1;
    flex-direction: column;
    justify-content: center;
    gap: 3px;
    min-width: 0;
    min-height: 52px;
    padding: 4px 2px;
    font-size: 0.7rem;
    white-space: nowrap;
  }

  .item:lang(km) {
    white-space: normal;
    overflow-wrap: anywhere;
    text-align: center;
    line-height: 1.6;
  }

  .item--back {
    order: -1;
    margin-top: 0;
  }
}
</style>
