<script setup lang="ts">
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
