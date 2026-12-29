<template>
  <div class="shell">
    <SkipLink />
    <AppNav />
    <main id="main" class="container main">
      <slot />
    </main>
    <AppFooter />
    <TabBar />
    <ToastHost />
  </div>
</template>

<style scoped>
.shell {
  display: flex;
  flex-direction: column;
  min-height: 100dvh;
}

/* Room for the tab bar on phones. While you type it goes away, so it doesn't sit on the keyboard. */
@media (max-width: 559px) {
  .shell {
    --tab-h: 62px;
    padding-bottom: var(--tab-h);
  }

  .shell:has(:is(input, textarea):focus) :deep(.tabs) {
    display: none;
  }
}

.main {
  flex: 1;
  padding-top: calc(var(--nav-h) + env(safe-area-inset-top));
}
</style>
