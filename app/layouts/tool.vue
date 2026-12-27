<script setup lang="ts">
// Full-screen layout for a single tool: no site nav or footer, so the page is only the tool.
// The page itself draws its slim top bar (Back + tool name).
</script>

<template>
  <div class="tool-shell">
    <SkipLink />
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
</style>
