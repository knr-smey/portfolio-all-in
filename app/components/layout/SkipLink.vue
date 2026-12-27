<script setup lang="ts">
// Keyboard shortcut past the navigation; only visible while focused.
import { site } from '~/data/site'
</script>

<template>
  <a href="#main" class="skip-link">{{ site.skipLink }}</a>
</template>

<style scoped>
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
