<template>
  <!-- Full-screen frame for the dashboard: no site menu or footer -->
  <div>
    <SkipLink />
    <main id="main">
      <slot />
    </main>
    <ToastHost />
    <ConfirmHost />
  </div>
</template>
