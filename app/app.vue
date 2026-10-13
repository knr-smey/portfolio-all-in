<script setup lang="ts">
import { site } from '~/data/site'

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
  <IntroLoader />
  <PageCurtain />
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
</template>
