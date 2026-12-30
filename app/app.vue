<script setup lang="ts">
import { site } from '~/data/site'

const ready = useState('catalog-ready', () => false)
const catalog = useState<CatalogEntry[]>('public-catalog', () => [])
const settings = computed(() => catalog.value.find(row => row.kind === 'site'))
const route = useRoute()
const image = (slot: string) => settings.value?.media.find(m => m.slot === slot)?.url
const pageCard = computed(() => catalog.value.find(row => row.kind === 'page' && row.slug === (route.path.split('/')[1] || 'home'))?.media.find(m => m.slot === 'social-card')?.url)
const { theme } = useTheme()
useHead(() => ({
  // The phone's status bar gets the page colour (--bg)
  meta: [{ name: 'theme-color', content: theme.value === 'light' ? '#faf9f5' : '#1f1e1d' }],
  title: settings.value?.data.name ?? site.name,
  link: [
    { rel: 'manifest', href: '/site.webmanifest' },
    { rel: 'icon', href: image('favicon') ?? '/favicon.svg' },
    { rel: 'apple-touch-icon', href: image('touch-icon') ?? '/apple-touch-icon.png' },
  ],
}))

// Defaults for every page; pages override title, description and image.
useSeoMeta({
  ogSiteName: () => settings.value?.data.name ?? site.name,
  ogType: 'website',
  ogTitle: () => settings.value?.data.name ?? site.name,
  description: () => settings.value?.data.description ?? site.description,
  ogDescription: () => settings.value?.data.description ?? site.description,
  ogImage: () => absoluteUrl(pageCard.value || image('social-card') || '/og-image.png'),
  ogImageWidth: 1200,
  ogImageHeight: 630,
  twitterCard: 'summary_large_image',
})
</script>

<template>
  <NuxtRouteAnnouncer />
  <!-- Thin bar on top while a page is loading; only appears if it takes longer than 200ms -->
  <NuxtLoadingIndicator color="var(--accent)" :height="2" :throttle="200" />
  <NewYearCurtain v-if="!route.path.startsWith('/admin')" />
  <NuxtLayout :key="route.path.startsWith('/admin') ? 'admin' : String(ready)">
    <NuxtPage />
  </NuxtLayout>
</template>
