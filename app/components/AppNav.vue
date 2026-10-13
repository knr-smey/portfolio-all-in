<script setup lang="ts">
import { site } from '~/data/site'

const sound = useUiSound()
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
          <NuxtLink :to="link.to" @mouseenter="sound.play('hover')" @click="sound.play('click')">
            {{ link.label }}
          </NuxtLink>
        </li>
        <li>
          <button
            type="button"
            class="sound"
            :aria-pressed="sound.enabled.value"
            :aria-label="sound.enabled.value ? site.sound.turnOff : site.sound.turnOn"
            :title="sound.enabled.value ? site.sound.turnOff : site.sound.turnOn"
            @click="sound.toggle()"
          >
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2"
              stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M11 5 6 9H3v6h3l5 4V5Z" />
              <template v-if="sound.enabled.value">
                <path d="M15.5 8.5a5 5 0 0 1 0 7" />
                <path d="M18.5 5.5a9 9 0 0 1 0 13" />
              </template>
              <path v-else d="m16 9 5 6m0-6-5 6" />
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

.links a:hover {
  color: var(--fg);
  background: var(--surface-2);
}

.sound {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: var(--muted);
  transition: color 0.2s, background 0.2s;
}

.sound:hover {
  color: var(--fg);
  background: var(--surface-2);
}

.sound[aria-pressed='true'] {
  color: var(--accent);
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
