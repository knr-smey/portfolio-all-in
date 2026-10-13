<script setup lang="ts">
import { site } from '~/data/site'

const { theme, toggle } = useTheme()
const themeLabel = computed(() => (theme.value === 'light' ? site.themeToDark : site.themeToLight))
</script>

<template>
  <header class="nav">
    <NuxtLink to="/" class="logo">
      <span class="logo__dot" aria-hidden="true" />
      {{ site.name }}
    </NuxtLink>

    <nav aria-label="Main">
      <ul class="links">
        <li v-for="link in site.nav" :key="link.to" :class="{ 'hide-small': link.hideOnSmall }">
          <NuxtLink :to="link.to">{{ link.label }}</NuxtLink>
        </li>
        <li>
          <button type="button" class="theme" :aria-label="themeLabel" :title="themeLabel" @click="toggle">
            <!-- Moon in light mode (go dark), sun in dark mode (go light) -->
            <svg v-if="theme === 'light'" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor"
              stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z" />
            </svg>
            <svg v-else viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2"
              stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <circle cx="12" cy="12" r="4" />
              <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
            </svg>
          </button>
        </li>
      </ul>
    </nav>
  </header>
</template>

<style scoped>
.nav {
  position: fixed;
  inset: 0 0 auto;
  z-index: 50;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: calc(14px + env(safe-area-inset-top)) max(var(--gutter), env(safe-area-inset-right)) 14px
    max(var(--gutter), env(safe-area-inset-left));
  background: linear-gradient(to bottom, var(--nav-fade), transparent);
}

.logo {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-family: var(--font-display);
  font-weight: 600;
  font-size: 1rem;
  text-decoration: none;
  white-space: nowrap;
}

.logo__dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 12px 2px color-mix(in srgb, var(--accent) 70%, transparent);
}

.links {
  display: flex;
  gap: 2px;
  padding: 4px;
  list-style: none;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--glass);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
}

.links a {
  display: block;
  padding: 8px 16px;
  border-radius: var(--radius-pill);
  font-size: 0.9rem;
  font-weight: 500;
  text-decoration: none;
  color: var(--muted);
  transition: color 0.2s, background 0.2s;
}

.links a:hover {
  color: var(--fg);
  background: var(--surface-2);
}

.theme {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: var(--muted);
  transition: color 0.2s, background 0.2s, transform 0.3s;
}

.theme:hover {
  color: var(--fg);
  background: var(--surface-2);
  transform: rotate(20deg);
}

@media (max-width: 419px) {
  .hide-small {
    display: none;
  }

  .links a {
    padding: 8px 12px;
  }
}
</style>
