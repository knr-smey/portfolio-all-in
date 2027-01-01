<script setup lang="ts">
import { site } from '~/data/site'

// A static build can stay online across New Year.
const currentYear = () => new Date().getFullYear()
const year = useState('footer-year', currentYear)
onMounted(() => { year.value = currentYear() })
const { version, commit } = useRuntimeConfig().public
const release = [`v${version}`, commit].filter(Boolean).join(' · ')
</script>

<template>
  <footer class="footer">
    <div class="container footer__inner">
      <p>© {{ year }} {{ site.footer }}</p>
      <p class="footer__version">{{ release }}</p>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  border-top: 1px solid var(--line);
  padding-block: 32px calc(32px + env(safe-area-inset-bottom));
  color: var(--muted);
  font-size: 0.875rem;
}

.footer__inner {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 8px 24px;
}

.footer__version {
  font-family: var(--font-mono);
  font-size: 0.8rem;
}
</style>
