<script setup lang="ts">
withDefaults(defineProps<{ to: string; variant?: 'primary' | 'ghost' }>(), { variant: 'ghost' })

const el = ref(null)
useMagnet(el)
</script>

<template>
  <NuxtLink ref="el" :to="to" class="btn" :class="{ 'btn--primary': variant === 'primary' }">
    <slot />
  </NuxtLink>
</template>
