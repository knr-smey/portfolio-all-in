<script setup lang="ts">
// Dashboard menu: a column on the left, or a bar with a menu button on phones.
import { adminMenu, adminText as text, type AdminSection } from '~/data/admin'
import { site } from '~/data/site'

const props = defineProps<{ active: AdminSection; /** Sections with changes that are not saved */ unsaved: Partial<Record<AdminSection, boolean>> }>()
defineEmits<{ logOut: [] }>()

const { theme, toggle } = useTheme()
const open = ref(false)
const menuButton = ref<HTMLButtonElement>()
function closeMenu() {
  if (!open.value) return
  open.value = false
  menuButton.value?.focus()
}
const expanded = ref(adminMenu.map(group => !group.label || group.sections.includes(props.active)))

watch(() => props.active, section => {
  const index = adminMenu.findIndex(group => group.sections.includes(section))
  if (index >= 0) expanded.value[index] = true
})

// Choosing something closes the menu on phones
const route = useRoute()
watch(() => route.fullPath, () => (open.value = false))
</script>

<template>
  <aside class="sidebar" @keydown.esc="closeMenu">
    <div class="brand">
      <span class="brand__mark" aria-hidden="true">{{ site.name.charAt(0) }}</span>
      <span class="brand__text">
        <strong>{{ site.name }}</strong>
        <span>{{ text.title }}</span>
      </span>
      <button ref="menuButton" type="button" class="menu-button" :aria-expanded="open" aria-controls="admin-menu" :aria-label="text.menu" @click="open = !open">
        <AdminIcon :name="open ? 'close' : 'menu'" />
      </button>
    </div>

    <div id="admin-menu" class="menu" :class="{ 'is-open': open }">
      <nav :aria-label="text.title">
        <template v-for="(group, index) in adminMenu" :key="index">
          <button
            v-if="group.label" :id="`admin-group-${index}`" type="button" class="item group-toggle"
            :class="{ 'is-active': !expanded[index] && group.sections.includes(active) }"
            :aria-expanded="expanded[index]" :aria-controls="`admin-links-${index}`"
            @click="expanded[index] = !expanded[index]"
          >
            <AdminIcon v-if="group.icon" :name="group.icon" />
            {{ group.label }}
            <span v-if="!expanded[index] && group.sections.some(key => unsaved[key])" class="item__dot">
              <span class="visually-hidden">{{ text.editor.unsaved }}</span>
            </span>
            <svg class="chevron" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
              <path d="m6 3 5 5-5 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </button>
          <ul v-show="expanded[index]" :id="`admin-links-${index}`" class="list" :class="{ nested: group.label }"
            :aria-labelledby="group.label ? `admin-group-${index}` : undefined">
            <li v-for="section in group.sections" :key="section">
              <NuxtLink
                @click="open = false"
                :to="{ path: '/admin', query: section === 'overview' ? {} : { section } }"
                class="item"
                :class="{ 'is-active': active === section }"
                :aria-current="active === section ? 'page' : undefined"
              >
                <AdminIcon :name="section" />
                <span>{{ text.sections[section].title }}</span>
                <span v-if="unsaved[section]" class="item__dot"><span class="visually-hidden">{{ text.editor.unsaved }}</span></span>
              </NuxtLink>
            </li>
          </ul>
        </template>
      </nav>

      <ul class="list list--bottom">
        <li>
          <a href="/" class="item" target="_blank" rel="noopener"><AdminIcon name="site" />{{ text.viewSite }}</a>
        </li>
        <li>
          <button type="button" class="item theme" :title="theme === 'light' ? text.darkMode : text.lightMode" @click="toggle">
            <AdminIcon name="theme" /><span class="visually-hidden">{{ theme === 'light' ? text.darkMode : text.lightMode }}</span>
          </button>
        </li>
        <li>
          <button type="button" class="item logout" @click="$emit('logOut')"><AdminIcon name="logout" />{{ text.logOut }}</button>
        </li>
      </ul>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  position: sticky;
  top: 0;
  z-index: 20;
  background: var(--surface);
  border-bottom: 1px solid var(--line);
  padding-top: env(safe-area-inset-top);
}

.brand, .item, .menu-button {
  display: flex;
  align-items: center;
  gap: 11px;
}

.brand { padding: 12px 18px; }
.brand__mark {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 11px;
  background: var(--accent);
  color: var(--bg);
  font: 650 1rem var(--font-display);
}
.brand__text { display: grid; flex: 1; line-height: 1.4; font-size: .95rem; }
.brand__text span { color: var(--muted); font-size: .78rem; }
.menu-button {
  justify-content: center;
  width: 44px;
  height: 44px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: transparent;
}

.menu {
  display: none;
  flex-direction: column;
  max-height: calc(100dvh - 74px - env(safe-area-inset-top));
  border-top: 1px solid var(--line);
}
.menu.is-open { display: flex; }
nav {
  overflow-y: auto;
  overscroll-behavior: contain;
  scrollbar-width: thin;
  scrollbar-color: color-mix(in srgb, var(--muted) 40%, transparent) transparent;
  padding: 12px;
  margin-right: 2px;
}
.list { list-style: none; padding: 0; margin: 0; }
.item {
  width: 100%;
  min-height: 44px;
  padding: 8px 12px;
  border: 0;
  border-radius: 10px;
  background: transparent;
  color: var(--fg);
  font-size: .9rem;
  font-weight: 600;
  line-height: 1.35;
  text-align: left;
  text-decoration: none;
}
.item :deep(svg) { flex: none; color: var(--muted); }
.item:hover { background: color-mix(in srgb, var(--fg) 6%, transparent); color: var(--fg); }
.item:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; }
.group-toggle { margin-top: 4px; }
.chevron { margin-left: auto; }
.group-toggle[aria-expanded="true"] .chevron { transform: rotate(90deg); }
.group-toggle[aria-expanded="true"] :deep(svg:first-child) { color: var(--accent); }
.list.nested {
  margin: 3px 0 8px 21px;
  padding-left: 8px;
  border-left: 1px solid var(--line);
}
.nested .item {
  gap: 9px;
  padding-inline: 10px;
  font-size: .855rem;
  font-weight: 500;
  color: var(--muted);
}
.nested .item:hover { color: var(--fg); }
.item.is-active {
  color: var(--fg);
  background: color-mix(in srgb, var(--accent) 16%, transparent);
  font-weight: 700;
}
.item.is-active :deep(svg) { color: var(--accent); }
.item__dot {
  flex: none;
  width: 7px;
  height: 7px;
  margin-left: auto;
  border-radius: 50%;
  background: var(--accent);
}
.list--bottom {
  display: grid;
  grid-template-columns: 1fr auto auto;
  gap: 2px;
  border-top: 1px solid var(--line);
  padding: 10px 12px calc(10px + env(safe-area-inset-bottom));
}
.list--bottom .item { color: var(--muted); font-size: .83rem; padding-inline: 6px; gap: 6px; white-space: nowrap; }
.list--bottom .item:hover { color: var(--fg); }
.list--bottom .logout:hover, .logout:hover :deep(svg) { color: var(--danger); }
.theme { justify-content: center; min-width: 44px; }

@media (min-width: 900px) {
  .sidebar {
    display: flex;
    flex-direction: column;
    height: 100dvh;
    border: 0;
    border-right: 1px solid var(--line);
  }
  .brand { padding: 21px 22px; }
  .menu-button { display: none; }
  .theme { min-width: 36px; }
  .menu { display: flex; flex: 1; min-height: 0; max-height: none; }
  nav { flex: 1; padding-block: 16px; }
  .item { min-height: 40px; }
  .nested .item { min-height: 36px; }
}
@media (prefers-reduced-motion: no-preference) {
  .chevron { transition: transform .16s ease; }
  .item { transition: background-color .16s ease, color .16s ease; }
}
</style>
