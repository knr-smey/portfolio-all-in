<script setup lang="ts">
import { gsap } from 'gsap'
import type { Stat } from '~/data/profile'

const props = defineProps<{ stat: Stat }>()

// Server renders the real number; the client counts up from 0 the first time it is seen
const display = ref(props.stat.value)
const el = ref<HTMLElement | null>(null)
let observer: IntersectionObserver | null = null

onMounted(() => {
  if (prefersReducedMotion() || !el.value) return
  display.value = 0
  observer = new IntersectionObserver(
    ([entry]) => {
      if (!entry?.isIntersecting) return
      observer?.disconnect()
      const counter = { n: 0 }
      gsap.to(counter, {
        n: props.stat.value,
        duration: 1.6,
        ease: 'power2.out',
        onUpdate: () => (display.value = Math.round(counter.n)),
      })
    },
    { threshold: 0.4 },
  )
  observer.observe(el.value)
})

onBeforeUnmount(() => observer?.disconnect())
</script>

<template>
  <div ref="el" class="stat">
    <dt class="stat__label">{{ stat.label }}</dt>
    <dd class="stat__value">{{ display }}{{ stat.suffix }}</dd>
  </div>
</template>

<style scoped>
.stat {
  display: flex;
  flex-direction: column-reverse;
}

.stat__value {
  font-family: var(--font-display);
  font-size: clamp(1.6rem, 4vw, 2.4rem);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.stat__label {
  color: var(--muted);
  font-size: 0.9rem;
}
</style>
