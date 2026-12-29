<script setup lang="ts">
import { techStack } from '~/data/techStack'

defineProps<{ label: string }>()

const tiles = techStack.map((tech) => ({ ...tech, brand: tech.color ?? `#${tech.icon.hex}` }))
</script>

<template>
  <div class="tech">
    <p class="eyebrow">{{ label }}</p>
    <ul class="tech__list">
      <li v-for="tile in tiles" :key="tile.name" class="tile" :style="{ '--brand': tile.brand }" :title="tile.name">
        <img v-if="tile.logo" :src="tile.logo" width="25" height="25" alt="" />
        <svg
          v-else-if="'stroke' in tile.icon"
          viewBox="0 0 24 24"
          width="22"
          height="22"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path :d="tile.icon.path" />
        </svg>
        <svg v-else viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
          <path :d="tile.icon.path" fill="currentColor" />
        </svg>
        <span class="visually-hidden">{{ tile.name }}</span>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.tech {
  display: grid;
  gap: 20px;
  margin-top: clamp(48px, 8vw, 72px);
}

.tech__list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  padding: 0;
  list-style: none;
}

.tile {
  display: grid;
  place-items: center;
  width: 52px;
  height: 52px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  color: var(--muted);
  transition: color 0.2s, border-color 0.2s;
  cursor: default;
}

.tile:hover {
  color: var(--brand);
  border-color: var(--muted);
}

@media (max-width: 419px) {
  .tile {
    width: 46px;
    height: 46px;
  }
}
</style>
