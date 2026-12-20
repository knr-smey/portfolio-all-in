<script setup lang="ts">
// Full-screen layout for a single tool: no site nav or footer, so the page is only the tool.
// The page itself draws its slim top bar (Back + tool name).
import { site } from '~/data/site'
</script>

<template>
  <div class="tool-shell">
    <a href="#main" class="skip-link">{{ site.skipLink }}</a>
    <main id="main" class="tool-main">
      <slot />
    </main>
    <ToastHost />
  </div>
</template>

<style scoped>
.tool-shell {
  min-height: 100dvh;
}

.tool-main {
  padding-bottom: calc(64px + env(safe-area-inset-bottom));
}

.skip-link {
  position: fixed;
  top: 12px;
  left: 12px;
  z-index: 200;
  padding: 10px 16px;
  border-radius: var(--radius-pill);
  background: var(--fg);
  color: var(--bg);
  font-weight: 600;
  transform: translateY(-200%);
}

.skip-link:focus {
  transform: none;
}
</style>
