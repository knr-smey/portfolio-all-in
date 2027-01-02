<script setup lang="ts">
// Placeholder with the same shape as the page that is loading, so little moves when it arrives.
import { adminText } from '~/data/admin'

export type SkeletonLayout = 'bot' | 'paper' | 'form' | 'cards'
defineProps<{ layout: SkeletonLayout }>()

// Number of fields in each card, per column
const columns = [[3, 2], [3, 2]]
</script>

<template>
  <div class="skeleton" role="status">
    <span class="visually-hidden">{{ adminText.loading }}</span>

    <template v-if="layout === 'bot'">
      <div class="card split">
        <div class="stack"><SkeletonBar width="30%" height="18px" /><SkeletonBar width="85%" /><SkeletonBar width="46px" height="26px" round /></div>
        <div class="stack"><SkeletonBar width="45%" /><SkeletonBar height="8px" round /><SkeletonBar width="140px" height="38px" round /></div>
      </div>
      <div class="columns">
        <div v-for="(cards, i) in columns" :key="i" class="stack">
          <div v-for="(fields, j) in cards" :key="j" class="card stack">
            <SkeletonBar width="35%" height="18px" />
            <div v-for="k in fields" :key="k" class="field"><SkeletonBar width="30%" /><SkeletonBar height="46px" class="input-shape" /></div>
          </div>
        </div>
      </div>
    </template>

    <template v-else-if="layout === 'paper' || layout === 'cards'">
      <div class="tiles">
        <div v-for="i in layout === 'paper' ? 4 : 6" :key="i" class="card stack"><SkeletonBar width="50%" /><SkeletonBar width="70%" height="24px" /><SkeletonBar width="60%" /></div>
      </div>
      <template v-if="layout === 'paper'">
        <div v-for="rows in [2, 4]" :key="rows" class="card stack">
          <SkeletonBar width="180px" height="18px" />
          <SkeletonBar v-for="i in rows" :key="i" :width="i % 2 ? '90%' : '75%'" />
        </div>
      </template>
    </template>

    <div v-else class="card stack">
      <div v-for="i in 5" :key="i" class="field"><SkeletonBar width="22%" /><SkeletonBar :height="i === 3 ? '110px' : '46px'" class="input-shape" /></div>
    </div>
  </div>
</template>

<style scoped>
.skeleton, .stack, .columns { display: grid; grid-template-columns: minmax(0, 1fr); align-content: start; gap: 16px; }
/* Quick answers never flash a placeholder */
.skeleton { animation: appear 0.2s 0.15s both; }
.card { padding: clamp(16px, 3vw, 24px); }
.field { display: grid; gap: 10px; }
.input-shape { border-radius: var(--radius-sm); }
.split { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap: 24px 48px; }
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 190px), 1fr)); gap: 16px; }

@keyframes appear {
  from { opacity: 0; }
}

@media (min-width: 1100px) {
  .columns { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
