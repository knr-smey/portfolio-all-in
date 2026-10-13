<script setup lang="ts">
import { site } from '~/data/site'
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
  background: linear-gradient(to bottom, rgb(12 14 24 / 0.85), rgb(12 14 24 / 0));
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
  box-shadow: 0 0 12px 2px rgb(143 227 255 / 0.7);
}

.links {
  display: flex;
  gap: 2px;
  padding: 4px;
  list-style: none;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: rgb(20 23 41 / 0.6);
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

.links a:hover,
.links a.router-link-exact-active {
  color: var(--fg);
  background: var(--surface-2);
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
