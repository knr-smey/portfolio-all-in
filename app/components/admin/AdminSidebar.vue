<script setup lang="ts">
// Dashboard menu: a column on the left, or a bar with a menu button on phones.
import { adminMenu, adminText as text, type AdminSection } from '~/data/admin'
import { site } from '~/data/site'

const props = defineProps<{ active: AdminSection; /** Sections with changes that are not saved */ unsaved: Partial<Record<AdminSection, boolean>> }>()
defineEmits<{ logOut: [] }>()

const { theme, toggle } = useTheme()
const open = ref(false)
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
  <aside class="sidebar" @keydown.esc="open = false">
    <div class="brand">
      <span class="brand__mark" aria-hidden="true">{{ site.name.charAt(0) }}</span>
      <span class="brand__text">
        <strong>{{ site.name }}</strong>
        <span>{{ text.title }}</span>
      </span>
      <button type="button" class="menu-button" :aria-expanded="open" aria-controls="admin-menu" :aria-label="text.menu" @click="open = !open">
        <AdminIcon name="menu" />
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
            {{ group.label }}
            <span v-if="!expanded[index] && group.sections.some(key => unsaved[key])" class="item__dot">
              <span class="visually-hidden">{{ text.editor.unsaved }}</span>
            </span>
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
              <path d="m6 3 5 5-5 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </button>
          <ul v-show="expanded[index]" :id="`admin-links-${index}`" class="list" :class="{ nested: group.label }"
            :aria-labelledby="group.label ? `admin-group-${index}` : undefined">
            <li v-for="section in group.sections" :key="section">
              <NuxtLink
                :to="{ path: '/admin', query: section === 'overview' ? {} : { section } }"
                class="item"
                :class="{ 'is-active': active === section }"
                :aria-current="active === section ? 'page' : undefined"
              >
                <AdminIcon :name="section" />
                {{ text.sections[section].title }}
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
          <button type="button" class="item" @click="toggle">
            <AdminIcon name="theme" />{{ theme === 'light' ? text.darkMode : text.lightMode }}
          </button>
        </li>
        <li>
          <button type="button" class="item" @click="$emit('logOut')"><AdminIcon name="logout" />{{ text.logOut }}</button>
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
  padding: 12px var(--gutter);
  padding-top: calc(12px + env(safe-area-inset-top));
  border-bottom: 1px solid var(--line);
  background: var(--surface);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand__mark {
  display: grid;
  flex: none;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: var(--accent);
  color: var(--bg);
  font-family: var(--font-display);
  font-weight: 600;
}

.brand__text {
  display: grid;
  flex: 1;
  font-size: 0.95rem;
  line-height: 1.3;
}

.brand__text span {
  color: var(--muted);
  font-size: 0.8rem;
}

.menu-button {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  background: transparent;
}

.menu {
  display: none;
  gap: 16px;
  max-height: calc(100dvh - 90px);
  padding-top: 16px;
  overflow-y: auto;
}

.menu.is-open {
  display: grid;
}

.list {
  display: grid;
  gap: 4px;
  padding: 0;
  list-style: none;
}

.item.group-toggle {
  margin-top: 6px;
  color: var(--fg);
  font-weight: 600;
}

.group-toggle svg {
  margin-left: auto;
}

.group-toggle[aria-expanded="true"] svg {
  transform: rotate(90deg);
}

.list.nested {
  margin: 4px 0 8px 12px;
  padding-left: 6px;
  border-left: 1px solid var(--line);
}

.nested .item :deep(svg) { flex: none; }

.nested .item {
  gap: 8px;
  font-size: 0.875rem;
}

.list--bottom {
  padding-top: 12px;
  border-top: 1px solid var(--line);
}

.item {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  min-height: 42px;
  padding: 8px 12px;
  border: 0;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--muted);
  font-size: 0.95rem;
  font-weight: 500;
  text-align: left;
  text-decoration: none;
  transition: background 0.2s, color 0.2s;
}

a.item:hover,
button.item:hover {
  background: var(--surface-2);
  color: var(--fg);
}

.item.is-active {
  background: color-mix(in srgb, var(--accent) 16%, var(--surface));
  color: var(--fg);
}

.item.is-active svg {
  color: var(--accent);
}

.item__dot {
  width: 8px;
  height: 8px;
  margin-left: auto;
  border-radius: 50%;
  background: var(--accent);
}

.item--planned {
  opacity: 0.6;
}

@media (min-width: 900px) {
  .sidebar {
    display: flex;
    flex-direction: column;
    gap: 28px;
    height: 100dvh;
    padding: 24px 16px;
    border-right: 1px solid var(--line);
    border-bottom: 0;
  }

  .brand {
    padding-inline: 8px;
  }

  .menu-button {
    display: none;
  }

  .menu {
    display: flex;
    flex: 1;
    flex-direction: column;
    justify-content: space-between;
    min-height: 0;
    max-height: none;
    padding-top: 0;
  }
}
</style>
