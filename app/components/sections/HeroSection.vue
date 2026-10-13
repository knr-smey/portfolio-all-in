<script setup lang="ts">
import { gsap } from 'gsap'
import { profile } from '~/data/profile'

const leadWords = profile.headline.lead.split(' ')
const highlightWords = profile.headline.highlight.split(' ')

const headline = ref<HTMLElement | null>(null)

onMounted(() => {
  if (prefersReducedMotion() || !headline.value) return
  gsap.from(headline.value.querySelectorAll('.word'), {
    yPercent: 110,
    duration: 0.9,
    ease: 'power4.out',
    stagger: 0.1,
    delay: 0.15,
  })
})
</script>

<template>
  <section class="hero" aria-labelledby="hero-title">
    <p class="eyebrow hero__eyebrow">
      <span class="pulse" aria-hidden="true" />
      {{ profile.availability }} · {{ profile.role }}
    </p>

    <h1 id="hero-title" ref="headline" class="hero__title">
      <span v-for="(word, i) in leadWords" :key="`l${i}`" class="mask"><span class="word">{{ word }}</span></span>
      <span v-for="(word, i) in highlightWords" :key="`h${i}`" class="mask">
        <span class="word gradient-text">{{ word }}</span>
      </span>
    </h1>

    <p class="hero__intro">{{ profile.intro }}</p>

    <div class="hero__actions">
      <MagneticButton to="/#work" variant="primary">{{ profile.ctaWork }}</MagneticButton>
      <MagneticButton to="/tools">{{ profile.ctaTools }}</MagneticButton>
    </div>

    <dl class="hero__stats">
      <StatCounter v-for="stat in profile.stats" :key="stat.label" :stat="stat" />
    </dl>
  </section>
</template>

<style scoped>
.hero {
  padding-block: clamp(48px, 12vh, 140px) clamp(48px, 8vw, 96px);
  max-width: 680px;
}

.hero__eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 10px;
}

.pulse {
  position: relative;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #5ee6a0;
}

.pulse::after {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: 50%;
  background: #5ee6a0;
  animation: pulse 1.8s ease-out infinite;
}

@keyframes pulse {
  to {
    transform: scale(3);
    opacity: 0;
  }
}

.hero__title {
  margin-block: 20px 24px;
  font-size: clamp(2.4rem, 8vw, 5rem);
  font-weight: 800;
  line-height: 1.05;
}

/* Each word slides up from behind its own mask */
.mask {
  display: inline-block;
  overflow: hidden;
  padding-bottom: 0.08em;
  margin-bottom: -0.08em;
  margin-right: 0.25em;
  vertical-align: bottom;
}

.word {
  display: inline-block;
}

.hero__intro {
  max-width: 540px;
  color: var(--muted);
  font-size: 1.1rem;
}

.hero__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 32px;
}

.hero__stats {
  display: flex;
  flex-wrap: wrap;
  gap: 24px 48px;
  margin-top: 56px;
}
</style>
