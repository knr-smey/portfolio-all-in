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
    <div class="markets">
      <section v-for="group in byMarket" :key="group.market.id">
        <h2>{{ group.market.name }}</h2>
        <LearnLessonList v-if="group.lessons.length" :lessons="group.lessons" />
        <p v-else class="muted">{{ text.soon(group.market.name) }}</p>
      </section>
    </div>
  </div>
</template>

<style scoped>
.lessons {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 40px;
}

.markets {
  display: grid;
  align-content: start;
  gap: 40px;
}

.lessons > :first-child {
  margin-bottom: 0;
}

h2 {
  margin-bottom: 16px;
  font-size: 1.3rem;
}

/* Wide screens: lessons for all markets on the left, for one market on the right */
@media (min-width: 1100px) {
  .lessons {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    column-gap: 56px;
  }

  .lessons > :first-child {
    grid-column: 1 / -1;
  }
}
</style>
