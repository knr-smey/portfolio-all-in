<script setup lang="ts">
import { telegramUrl } from '~/data/tools/trade-learn'

definePageMeta({ layout: 'learn' })
const { text: all } = useTradeLearn()
const text = all.home
useLearnSeo(all.name, text.intro)
</script>

<template>
  <div class="home">
    <LearnHead :title="text.title" :intro="text.intro">
      <div class="buttons">
        <NuxtLink to="/tools/trade-learn/lessons" class="btn btn--primary">{{ text.start }}</NuxtLink>
        <LearnTelegram />
      </div>
      <p v-if="!telegramUrl" id="telegram-note" class="muted note">{{ text.telegramNote }}</p>
    </LearnHead>

    <LearnRiskBox />

    <section aria-labelledby="teach-title">
      <h2 id="teach-title">{{ text.teachTitle }}</h2>
      <ul class="cards">
        <li v-for="item in text.teach" :key="item.to" class="card">
          <h3>{{ item.title }}</h3>
          <p class="muted">{{ item.body }}</p>
          <NuxtLink :to="item.to" class="text-link">{{ item.link }} <span aria-hidden="true">→</span></NuxtLink>
        </li>
      </ul>
    </section>

    <section aria-labelledby="markets-title">
      <h2 id="markets-title">{{ text.marketsTitle }}</h2>
      <LearnMarketList />
      <NuxtLink to="/tools/chart" class="text-link chart-link">{{ text.chartLink }} <span aria-hidden="true">→</span></NuxtLink>
    </section>
  </div>
</template>

<style scoped>
.home {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 48px;
}

.home > :first-child {
  margin-bottom: 0;
}

.buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.note {
  font-size: 0.9rem;
}

h2 {
  margin-bottom: 20px;
  font-size: 1.4rem;
}

h3 {
  font-size: 1.05rem;
}

.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
  gap: 16px;
  padding: 0;
  list-style: none;
}

.cards li {
  display: grid;
  grid-template-rows: auto 1fr auto;
  gap: 10px;
  padding: 24px;
}

.chart-link {
  margin-top: 20px;
}
</style>
