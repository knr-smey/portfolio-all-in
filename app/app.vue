<script setup lang="ts">
import { site } from '~/data/site'

// Apply the saved / system theme before the first paint
useHead({ script: [{ key: 'theme-init', tagPosition: 'head', innerHTML: themeInitScript }] })

// Defaults for every page; pages override title, description and image.
useSeoMeta({
  ogSiteName: site.name,
  ogType: 'website',
  ogTitle: site.name,
  ogDescription: site.description,
  ogImage: absoluteUrl('/og-image.png'),
  ogImageWidth: 1200,
  ogImageHeight: 630,
  twitterCard: 'summary_large_image',
})
</script>

<template>
  <NuxtRouteAnnouncer />
  <!-- Thin bar on top while a page is loading; only appears if it takes longer than 200ms -->
  <NuxtLoadingIndicator color="var(--accent)" :height="2" :throttle="200" />
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
</template>
