<script setup lang="ts">
// Trade Learn is part of the chart tool: the same menu on the left (at the bottom on phones),
// its own tabs on top, and the risk warning at the end of every page.
</script>

<template>
  <div class="learn-shell">
    <SkipLink />
    <ChartSidebar view="learn" class="learn-menu" />
    <div class="learn-page">
      <LearnBar />
      <main id="main" class="container learn-main">
        <slot />
      </main>
      <LearnFooter />
    </div>
  </div>
</template>

<style scoped>
.learn-shell {
  display: flex;
  min-height: 100dvh;
}

.learn-menu {
  position: sticky;
  top: 0;
  height: 100dvh;
}

.learn-page {
  --max: none; /* full width, like the chart */
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
}

.learn-main {
  flex: 1;
  padding-block: clamp(24px, 3vw, 36px) 64px;
}

/* Phones: the menu stays at the bottom of the screen */
@media (max-width: 767px) {
  .learn-shell {
    flex-direction: column;
  }

  .learn-menu {
    top: auto;
    bottom: 0;
    z-index: 50;
    order: 1;
    height: auto;
  }
}
</style>
