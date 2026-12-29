<script setup lang="ts">
import type { Tool } from '~/data/tools'
import { sections } from '~/data/site'

defineProps<{ tool: Tool; headingLevel?: 'h2' | 'h3' }>()
</script>

<template>
  <NuxtLink :to="`/tools/${tool.slug}`" class="card tool">
    <span class="tool__icon"><img v-if="tool.image" :src="tool.image" width="28" height="28" alt="" /><ToolIcon v-else :name="tool.icon" /></span>
    <component :is="headingLevel ?? 'h3'" class="tool__name">{{ tool.name }}</component>
    <p class="tool__desc">{{ tool.description }}</p>
    <span class="text-link tool__more">{{ sections.tools.cardLink }} <span aria-hidden="true">→</span></span>
  </NuxtLink>
</template>

<style scoped>
.tool {
  display: grid;
  grid-template-rows: auto auto 1fr auto;
  gap: 10px;
  padding: 28px;
  text-decoration: none;
  transition: border-color 0.2s;
}

.tool:hover {
  border-color: var(--muted);
}

.tool__icon {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  margin-bottom: 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  color: var(--fg);
}

.tool__name {
  font-size: 1.05rem;
}

.tool__desc {
  color: var(--muted);
  font-size: 0.95rem;
}

.tool__more {
  margin-top: 12px;
}

.tool:hover .tool__more span {
  transform: translateX(3px);
}
</style>
