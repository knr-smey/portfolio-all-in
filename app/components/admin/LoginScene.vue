<script setup lang="ts">
// Full-screen background of the login page: a warm sky with thin arcs and clouds. Only CSS, no images.
import { site } from '~/data/site'
</script>

<template>
  <div class="scene">
    <div class="sky" aria-hidden="true">
      <span class="arc" /><span class="arc arc--mid" /><span class="arc arc--small" />
      <span class="clouds" />
    </div>
    <NuxtLink to="/" class="brand">{{ site.name }}</NuxtLink>
    <div class="middle"><slot /></div>
  </div>
</template>

<style scoped>
.scene {
  position: relative;
  display: grid;
  grid-template-rows: auto 1fr;
  min-height: 100dvh;
  padding: calc(24px + env(safe-area-inset-top)) var(--gutter) calc(24px + env(safe-area-inset-bottom));
  overflow: hidden;
  isolation: isolate;
}

.sky {
  position: absolute;
  inset: 0;
  z-index: -1;
  background: linear-gradient(
    color-mix(in srgb, var(--accent) 42%, var(--bg)),
    color-mix(in srgb, var(--warm) 22%, var(--bg)) 48%,
    var(--bg) 88%
  );
}

.arc {
  position: absolute;
  top: 36%;
  left: 50%;
  width: max(1250px, 92vw);
  aspect-ratio: 1;
  border: 1px solid color-mix(in srgb, var(--surface) 75%, transparent);
  border-radius: 50%;
  translate: -50% 0;
}

.arc--mid {
  top: 46%;
  width: max(980px, 72vw);
}

.arc--small {
  top: 56%;
  width: max(740px, 54vw);
}

/* Soft clouds along the bottom */
.clouds {
  position: absolute;
  inset: 50% 0 0;
  --cloud: color-mix(in srgb, var(--surface) 90%, transparent);
  background:
    radial-gradient(closest-side, var(--cloud), transparent) -12% 60% / 46% 62% no-repeat,
    radial-gradient(closest-side, var(--cloud), transparent) 14% 115% / 52% 70% no-repeat,
    radial-gradient(closest-side, var(--cloud), transparent) 60% 130% / 60% 66% no-repeat,
    radial-gradient(closest-side, var(--cloud), transparent) 96% 100% / 44% 74% no-repeat,
    radial-gradient(closest-side, var(--cloud), transparent) 112% 38% / 38% 48% no-repeat;
}

.brand {
  display: inline-flex;
  align-items: center;
  justify-self: start;
  min-height: 44px;
  color: var(--fg);
  font-weight: 700;
  text-decoration: none;
}

.middle {
  display: grid;
  place-items: center;
  padding-block: 32px;
}
</style>
