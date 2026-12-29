<script setup lang="ts">
import { profile } from '~/data/profile'

useSeoMeta({ author: profile.name })
useHead({ meta: [{ name: 'profile:role', content: profile.role }] })
const root = ref<HTMLElement | null>(null)
useReveal(root)
</script>

<template>
  <div ref="root">
    <HeroSection />
    <AboutSection />
    <WorkSection />
    <ToolsPreview />
    <ContactSection />
  </div>
</template>
