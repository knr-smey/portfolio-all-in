<script setup lang="ts">
const root = ref<HTMLElement | null>(null)
useReveal(root)
</script>

<template>
  <div ref="root">
    <HeroBackground />
    <HeroSection />
    <WorkSection />
    <ToolsPreview />
    <ContactSection />
  </div>
</template>
