<script setup lang="ts">
const { text } = useTradeLearn()
const route = useRoute()
const base = '/tools/trade-learn'
const items = [
  { to: base, label: text.nav.home },
  { to: `${base}/lessons`, label: text.nav.lessons },
  { to: `${base}/calculator`, label: text.nav.calculator },
  { to: `${base}/results`, label: text.nav.results },
]
const path = computed(() => route.path.replace(/\/$/, ''))
const isOn = (to: string) => (to === base ? path.value === base : path.value.startsWith(to))
</script>

<template>
  <header class="bar">
    <div class="container bar__inner">
      <p class="bar__name">{{ text.name }}</p>
      <nav class="bar__nav" :aria-label="text.navLabel">
        <NuxtLink v-for="item in items" :key="item.to" :to="item.to" :class="{ 'is-on': isOn(item.to) }" :aria-current="isOn(item.to) ? 'page' : undefined">
          {{ item.label }}
        </NuxtLink>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.bar {
  position: sticky;
  top: 0;
  z-index: 50;
  padding-top: env(safe-area-inset-top);
  border-bottom: 1px solid var(--line);
  background: var(--bg);
}

.bar__inner {
  display: grid;
  align-items: center;
  column-gap: 12px;
  padding-top: 12px;
}

.bar__name {
  font-family: var(--font-display);
  font-size: 0.95rem;
  font-weight: 600;
}

.bar__nav {
  display: flex;
  justify-content: space-between;
}

.bar__nav a {
  display: grid;
  align-items: center;
  min-height: 44px;
  border-bottom: 2px solid transparent;
  color: var(--muted);
  font-size: 0.9rem;
  font-weight: 600;
  text-decoration: none;
}

.bar__nav a:hover,
.bar__nav .is-on {
  color: var(--fg);
}

.bar__nav .is-on {
  border-color: var(--accent);
}

@media (min-width: 640px) {
  .bar__inner {
    grid-template-columns: auto 1fr;
    padding-top: 0;
    min-height: 64px;
  }

  .bar__nav {
    justify-content: flex-end;
    gap: 24px;
  }

  .bar__nav a {
    min-height: 64px;
  }
}
</style>
