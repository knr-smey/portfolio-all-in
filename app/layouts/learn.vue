<script setup lang="ts">
// Layout of Trade Learn: its own menu on top and the risk warning at the bottom of every page.
</script>

<template>
  <div class="learn-shell">
    <SkipLink />
    <LearnBar />
    <main id="main" class="container learn-main">
      <slot />
    </main>
    <LearnFooter />
  </div>
</template>

<style scoped>
.learn-shell {
  display: flex;
  flex-direction: column;
  min-height: 100dvh;
}

.learn-main {
  flex: 1;
  padding-block: clamp(28px, 5vw, 48px) 80px;
}
</style>
