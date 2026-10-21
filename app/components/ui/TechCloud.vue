<script setup lang="ts">
import { techStack } from '~/data/techStack'

defineProps<{ label: string }>()

// Fixed "random" offsets (same on server and client) so the tiles look scattered and float out of sync
const tiles = techStack.map((tech, i) => ({
  ...tech,
  hover: tech.color ?? `#${tech.icon.hex}`,
  offset: `${((i * 37) % 5) - 2}`,
  delay: `${-((i * 0.53) % 3).toFixed(2)}s`,
  duration: `${(3 + ((i * 7) % 5) * 0.4).toFixed(1)}s`,
}))
</script>

<template>
  <div class="tech">
    <p class="eyebrow">{{ label }}</p>
    <ul class="tech__cloud">
      <li
        v-for="tile in tiles"
        :key="tile.name"
        class="tile"
        :style="{ '--brand': tile.hover, '--offset': tile.offset, '--delay': tile.delay, '--duration': tile.duration }"
        :title="tile.name"
      >
        <svg
          v-if="'stroke' in tile.icon"
          viewBox="0 0 24 24"
          width="26"
          height="26"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path :d="tile.icon.path" />
        </svg>
        <svg v-else viewBox="0 0 24 24" width="26" height="26" aria-hidden="true">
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
  gap: 16px;
  margin-top: 16px;
}

.tech__cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  padding: 8px 0 12px;
  list-style: none;
}

.tile {
  display: grid;
  place-items: center;
  width: 56px;
  height: 56px;
  border: 1px solid var(--line);
  border-radius: 16px;
  background: var(--surface);
  color: var(--muted);
  translate: 0 calc(var(--offset) * 5px);
  animation: float var(--duration) ease-in-out var(--delay) infinite alternate;
  transition: color 0.25s, border-color 0.25s, box-shadow 0.25s, scale 0.25s;
  cursor: default;
}

.tile:hover {
  color: var(--brand);
  border-color: color-mix(in srgb, var(--brand) 60%, transparent);
  box-shadow: 0 0 24px color-mix(in srgb, var(--brand) 35%, transparent);
  scale: 1.12;
}

@keyframes float {
  from {
    transform: translateY(-5px) rotate(-2deg);
  }
  to {
    transform: translateY(5px) rotate(2deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .tile {
    animation: none;
  }
}

@media (max-width: 419px) {
  .tech__cloud {
    gap: 10px;
  }

  .tile {
    width: 48px;
    height: 48px;
    border-radius: 14px;
  }
}
</style>
