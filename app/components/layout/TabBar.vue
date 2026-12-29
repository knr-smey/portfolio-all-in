<script setup lang="ts">
// Phones only: the menu as a tab bar at the bottom, like an app.
// Shows Home and the menu links that aren't set to "hide on small" in the dashboard.
import { site } from '~/data/site'

const icons: Record<string, string> = {
  '/': 'M4 11 12 4l8 7v9h-5.500v-6h-5v6H4z',
  '/#about': 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM4 20c1-4 4-5.500 8-5.500s7 1.500 8 5.500',
  '/#work': 'M3 8h18v12H3zM8 8V4h8v4M3 13h18',
  '/tools': 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
  '/share': 'M6 3h9l4 4v14H6zM9 12h7M9 16h7',
  '/#contact': 'M3 5h18v14H3zM3 6l9 7 9-7',
}
const otherIcon = 'M5 12h14M13 6l6 6-6 6'

const tabs = computed(() => [{ label: site.homeTab, to: '/' }, ...site.nav.filter((link) => !link.hideOnSmall).slice(0, 4)])
const route = useRoute()
const goHome = useHomeLink()

// On the home page, the section you are reading decides the tab
const section = ref('')
function onScroll() {
  if (route.path !== '/') return
  const reading = tabs.value.filter((tab) => {
    const box = tab.to.startsWith('/#') && document.getElementById(tab.to.slice(2))?.getBoundingClientRect()
    return box && box.top < window.innerHeight / 2 && box.bottom > window.innerHeight / 3
  })
  section.value = reading.at(-1)?.to ?? ''
}
onMounted(() => {
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
})
onBeforeUnmount(() => window.removeEventListener('scroll', onScroll))

const active = computed(() => {
  if (route.path === '/') return section.value || '/'
  return tabs.value.find((tab) => tab.to !== '/' && route.path.startsWith(tab.to.replace('#', '')))?.to
})
</script>

<template>
  <nav class="tabs" aria-label="Main">
    <NuxtLink
      v-for="tab in tabs"
      :key="tab.to"
      :to="tab.to"
      class="tab"
      :class="{ 'is-active': active === tab.to }"
      :aria-current="active === tab.to ? 'true' : undefined"
      @click="goHome($event, tab.to)"
    >
      <span class="tab__icon">
        <svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.8"
          stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path :d="icons[tab.to] ?? otherIcon" />
        </svg>
      </span>
      {{ tab.label }}
    </NuxtLink>
  </nav>
</template>

<style scoped>
.tabs {
  display: none;
}

@media (max-width: 559px) {
  .tabs {
    position: fixed;
    inset: auto 0 0;
    z-index: 50;
    display: flex;
    height: calc(var(--tab-h) + env(safe-area-inset-bottom));
    padding: 0 8px env(safe-area-inset-bottom);
    border-top: 1px solid var(--line);
    background: var(--surface);
  }
}

.tab {
  display: grid;
  flex: 1;
  min-width: 0;
  align-content: center;
  justify-items: center;
  gap: 2px;
  overflow: hidden;
  color: var(--muted);
  font-size: 0.72rem;
  font-weight: 600;
  line-height: 1.3;
  text-decoration: none;
  white-space: nowrap;
}

.tab__icon {
  display: grid;
  place-items: center;
  width: 52px;
  height: 30px;
  border-radius: var(--radius-pill);
  transition: background 0.2s;
}

.tab.is-active {
  color: var(--accent);
}

.tab.is-active .tab__icon {
  background: color-mix(in srgb, var(--accent) 15%, transparent);
}

.tab:active .tab__icon {
  background: var(--surface-2);
}

.tab:focus-visible {
  outline-offset: -4px;
}
</style>
