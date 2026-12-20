<script setup lang="ts">
// Slim bar on top of a tool page: a Back button and the tool's name, nothing else.
import { toolsPageText as text } from '~/data/tools/page'

defineProps<{ name: string }>()

const router = useRouter()

// Go back to wherever the visitor came from inside the site (home, tools list…);
// opened from a shared link, there is nothing to go back to, so go to the tools list.
function goBack(e: MouseEvent) {
  if (window.history.state?.back) {
    e.preventDefault()
    router.back()
  }
}
</script>

<template>
  <header class="bar">
    <div class="container bar__inner">
      <NuxtLink to="/tools" class="back" @click="goBack">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"
          stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M19 12H5M11 18l-6-6 6-6" />
        </svg>
        {{ text.back }}
      </NuxtLink>
      <p class="bar__name">{{ name }}</p>
    </div>
  </header>
</template>

<style scoped>
.bar {
  position: sticky;
  top: 0;
  z-index: 50;
  padding-top: env(safe-area-inset-top);
  border-bottom: 1px solid var(--line);
  background: var(--bg);
}

.bar__inner {
  display: flex;
  align-items: center;
  gap: 16px;
  height: 60px;
}

.back {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 38px;
  padding: 6px 16px 6px 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  font-size: 0.9rem;
  font-weight: 600;
  text-decoration: none;
  transition: border-color 0.2s;
}

.back:hover {
  border-color: var(--muted);
}

.bar__name {
  overflow: hidden;
  color: var(--muted);
  font-size: 0.9rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
