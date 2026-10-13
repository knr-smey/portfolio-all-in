<script setup lang="ts">
import type { Tool } from '~/data/tools'
import { sections } from '~/data/site'

defineProps<{ tool: Tool; headingLevel?: 'h2' | 'h3' }>()
</script>

<template>
  <NuxtLink :to="`/tools/${tool.slug}`" class="card tool">
    <span class="tool__icon"><ToolIcon :name="tool.icon" /></span>
    <component :is="headingLevel ?? 'h3'" class="tool__name">{{ tool.name }}</component>
    <p class="tool__desc">{{ tool.description }}</p>
    <span class="tool__more">{{ sections.tools.cardLink }} →</span>
  </NuxtLink>
</template>

<style scoped>
.tool {
  display: grid;
  align-content: start;
  gap: 12px;
  padding: 24px;
  text-decoration: none;
  transition: border-color 0.3s, transform 0.3s, background 0.3s;
}

.tool:hover {
  border-color: color-mix(in srgb, var(--violet) 50%, transparent);
  background: var(--surface-2);
  transform: translateY(-4px);
}

.tool__icon {
  display: grid;
  place-items: center;
  width: 48px;
  height: 48px;
  border-radius: 14px;
  background: var(--surface-2);
  color: var(--violet);
}

.tool__name {
  font-size: 1.15rem;
}

.tool__desc {
  color: var(--muted);
}

.tool__more {
  margin-top: 4px;
  font-weight: 600;
  color: var(--violet);
}
</style>
