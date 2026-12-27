<template>
  <div class="shell">
    <SkipLink />
    <AppNav />
    <main id="main" class="container main">
      <slot />
    </main>
    <AppFooter />
    <ToastHost />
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
</style>
