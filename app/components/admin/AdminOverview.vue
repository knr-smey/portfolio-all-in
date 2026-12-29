<script setup lang="ts">
import { TIMELINE_KINDS, type Timelines } from '~/utils/timeline'
import { adminSections, adminText as text } from '~/data/admin'

defineProps<{ timelines: Timelines }>()
</script>

<template>
  <div class="cards">
    <NuxtLink to="/admin?section=profile" class="card stat">
      <span class="stat__top"><span class="stat__icon"><AdminIcon name="profile" /></span>Profile</span>
      <span class="muted">Headline, portrait, buttons and statistics</span>
      <span class="text-link">Edit <span aria-hidden="true">→</span></span>
    </NuxtLink>
    <NuxtLink v-for="kind in TIMELINE_KINDS" :key="kind" :to="{ path: '/admin', query: { section: kind } }" class="card stat">
      <span class="stat__top">
        <span class="stat__icon"><AdminIcon :name="kind" /></span>
        {{ text.sections[kind].title }}
      </span>
      <strong class="stat__count">{{ timelines[kind].length }}</strong>
      <span class="muted stat__latest">
        {{ timelines[kind][0] ? text.overview.first(timelines[kind][0].title) : text.editor.empty }}
      </span>
      <span class="text-link">{{ text.overview.edit }} <span aria-hidden="true">→</span></span>
    </NuxtLink>
    <NuxtLink v-for="key in adminSections.slice(4)" :key="key" :to="{ path: '/admin', query: { section: key } }" class="card stat">
      <span class="stat__top"><span class="stat__icon"><AdminIcon :name="key" /></span>{{ text.sections[key].title }}</span>
      <span class="muted">{{ text.sections[key].intro }}</span>
      <span class="text-link">Open <span aria-hidden="true">→</span></span>
    </NuxtLink>
  </div>
</template>

<style scoped>
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
  gap: 16px;
}

.stat {
  display: grid;
  gap: 8px;
  padding: 24px;
  text-decoration: none;
  transition: border-color 0.2s;
}

.stat:hover {
  border-color: var(--muted);
}

.stat__top {
  display: flex;
  align-items: center;
  gap: 12px;
  font-weight: 600;
}

.stat__icon {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: color-mix(in srgb, var(--accent) 16%, var(--surface));
  color: var(--accent);
}

.stat__count {
  margin-top: 8px;
  font-family: var(--font-display);
  font-size: 2.2rem;
  line-height: 1.1;
}

.stat__latest {
  margin-bottom: 8px;
  font-size: 0.9rem;
}
</style>
