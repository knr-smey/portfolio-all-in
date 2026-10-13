<script setup lang="ts">
import { site } from '~/data/site'
</script>

<template>
  <div class="shell">
    <a href="#main" class="skip-link">{{ site.skipLink }}</a>
    <AppNav />
    <main id="main" class="container main">
      <slot />
    </main>
    <AppFooter />
    <ToastHost />
    <ClientOnly>
      <CustomCursor />
    </ClientOnly>
  </div>
</template>

<style scoped>
.shell {
  display: flex;
  flex-direction: column;
  min-height: 100dvh;
}

.main {
  flex: 1;
  padding-top: calc(var(--nav-h) + env(safe-area-inset-top));
}

.skip-link {
  position: fixed;
  top: 12px;
  left: 12px;
  z-index: 200;
  padding: 10px 16px;
  border-radius: var(--radius-pill);
  background: var(--accent);
  color: var(--bg);
  font-weight: 600;
  transform: translateY(-200%);
}

.skip-link:focus {
  transform: none;
}
</style>
