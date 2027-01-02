<script setup lang="ts">
// The whole dashboard as a placeholder, while the login is being checked.
import { adminSections } from '~/data/admin'
import type { SkeletonLayout } from './AdminSkeleton.vue'

defineProps<{ layout: SkeletonLayout }>()
</script>

<template>
  <div class="shell">
    <div class="side" aria-hidden="true">
      <div class="brand"><SkeletonBar width="38px" height="38px" class="mark" /><SkeletonBar width="110px" /></div>
      <div class="menu"><SkeletonBar v-for="(section, i) in adminSections" :key="section" :width="`${45 + (i % 3) * 12}%`" /></div>
    </div>
    <div class="content">
      <div class="head" aria-hidden="true"><SkeletonBar width="200px" height="28px" /><SkeletonBar width="320px" /></div>
      <AdminSkeleton :layout="layout" />
    </div>
  </div>
</template>

<style scoped>
.side { padding: 12px var(--gutter); border-bottom: 1px solid var(--line); background: var(--surface); }
.brand { display: flex; align-items: center; gap: 12px; min-height: 42px; }
.mark { border-radius: 10px; }
.menu { display: none; }
.content { min-width: 0; padding: 28px var(--gutter) 0; }
.head { display: grid; gap: 14px; margin-bottom: 28px; }

@media (min-width: 900px) {
  .shell { display: grid; grid-template-columns: 256px minmax(0, 1fr); }
  .side { height: 100dvh; padding: 24px; border-right: 1px solid var(--line); border-bottom: 0; }
  .menu { display: grid; gap: 33px; margin-top: 44px; }
  .content { padding: 40px clamp(24px, 4vw, 56px) 0; }
}
</style>
