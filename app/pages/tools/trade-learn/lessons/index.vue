<script setup lang="ts">
import { markets } from '~/data/tools/trade-learn/markets'

definePageMeta({ layout: 'learn' })
const { text: all, lessons } = useTradeLearn()
const text = all.lessons
useLearnSeo(text.title, text.intro)

const core = lessons.filter((l) => !l.market)
const byMarket = markets.map((market) => ({ market, lessons: lessons.filter((l) => l.market === market.id) }))
</script>

<template>
  <div class="lessons">
    <LearnHead :title="text.title" :intro="text.intro" />
    <section>
      <h2>{{ text.core }}</h2>
      <LearnLessonList :lessons="core" />
    </section>
    <section v-for="group in byMarket" :key="group.market.id">
      <h2>{{ group.market.name }}</h2>
      <LearnLessonList v-if="group.lessons.length" :lessons="group.lessons" />
      <p v-else class="muted">{{ text.soon(group.market.name) }}</p>
    </section>
  </div>
</template>

<style scoped>
.lessons {
  display: grid;
  gap: 48px;
  max-width: 800px;
}

.lessons > :first-child {
  margin-bottom: 0;
}

h2 {
  margin-bottom: 16px;
  font-size: 1.3rem;
}
</style>
