<script setup lang="ts">
import { gsap } from 'gsap'
import { profile } from '~/data/profile'

const hero = ref<HTMLElement | null>(null)
let ctx: gsap.Context | null = null

function playEntrance() {
  if (!hero.value) return
  ctx = gsap.context(() => {
    const intro = gsap.timeline({ defaults: { ease: 'power4.out' } })
    intro
      .from('.hero__photo', { y: 60, opacity: 0, duration: 1.4 })
      .from('.word', { yPercent: 110, duration: 0.9, stagger: 0.08 }, 0.2)
      .from('.hero__intro, .hero__actions, .hero__eyebrow', { y: 20, opacity: 0, duration: 0.8, stagger: 0.08 }, 0.7)

    // Photo drifts down slower than the page while scrolling (parallax)
    gsap.to('.hero__photo', {
      yPercent: 12,
      ease: 'none',
      scrollTrigger: { trigger: hero.value, start: 'top top', end: 'bottom top', scrub: true },
    })
  }, hero.value)
}

onMounted(() => {
  if (prefersReducedMotion() || !hero.value) return
  // While the opening intro covers the page, wait for it so the entrance is actually seen
  if (document.documentElement.classList.contains('intro-playing')) {
    window.addEventListener('intro:done', playEntrance, { once: true })
  } else {
    playEntrance()
  }
})

onBeforeUnmount(() => window.removeEventListener('intro:done', playEntrance))

onBeforeUnmount(() => ctx?.revert())
</script>

<template>
  <section ref="hero" class="hero" aria-labelledby="hero-title">
    <div class="hero__stage">
      <NuxtImg
        class="hero__photo"
        :src="profile.photo.src"
        :alt="profile.photo.alt"
        :width="profile.photo.width"
        :height="profile.photo.height"
        sizes="xs:100vw md:760px"
        fetchpriority="high"
        preload
      />

      <p class="eyebrow hero__eyebrow">
        <span class="pulse" aria-hidden="true" />
        {{ profile.availability }}
      </p>

      <!-- Outline effect: grows each filled letter by a couple of pixels and keeps only the ring.
           Unlike text-stroke, this never shows the overlapping shapes inside the font's letters. -->
      <svg class="visually-hidden" aria-hidden="true" focusable="false">
        <filter id="text-outline" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
          <feMorphology in="SourceAlpha" operator="dilate" radius="2" result="thick" />
          <feComposite in="thick" in2="SourceAlpha" operator="out" result="ring" />
          <feFlood style="flood-color: var(--fg)" />
          <feComposite in2="ring" operator="in" />
        </filter>
        <filter id="text-outline-thin" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
          <feMorphology in="SourceAlpha" operator="dilate" radius="1" result="thick" />
          <feComposite in="thick" in2="SourceAlpha" operator="out" result="ring" />
          <feFlood style="flood-color: var(--fg)" />
          <feComposite in2="ring" operator="in" />
        </filter>
      </svg>

      <!-- The headline is drawn twice with identical layout:
           back layer (real h1): solid words, sits BEHIND the photo so the face covers them;
           front layer (decorative copy): outline words, sits IN FRONT so the face shows through. -->
      <h1 id="hero-title" class="hero__title hero__title--back">
        <span v-for="(line, l) in profile.headline" :key="l" class="line" :class="`line--${l + 1}`">
          <span v-for="(word, w) in line" :key="w" class="mask">
            <span class="word" :class="`word--${word.style}`">{{ word.text }}</span>
          </span>
        </span>
      </h1>
      <div class="hero__title hero__title--front" aria-hidden="true">
        <span v-for="(line, l) in profile.headline" :key="l" class="line" :class="`line--${l + 1}`">
          <span v-for="(word, w) in line" :key="w" class="mask">
            <span class="word" :class="`word--${word.style}`">{{ word.text }}</span>
          </span>
        </span>
      </div>

      <div class="hero__bottom">
        <p class="hero__intro">{{ profile.heroIntro }}</p>
        <div class="hero__actions">
          <MagneticButton to="/#work" variant="primary">{{ profile.ctaWork }}</MagneticButton>
          <MagneticButton to="/tools">{{ profile.ctaTools }}</MagneticButton>
        </div>
      </div>
    </div>

    <dl class="hero__stats">
      <StatCounter v-for="stat in profile.stats" :key="stat.label" :stat="stat" />
    </dl>
  </section>
</template>

<style scoped>
.hero {
  padding-bottom: clamp(48px, 8vw, 96px);
}

/* All layers share one grid cell so text sits on top of the photo */
.hero__stage {
  position: relative;
  display: grid;
  min-height: min(calc(100svh - var(--nav-h)), 920px);
  overflow: hidden;
  /* Break out of the page padding so the photo can be centred on the full width */
  margin-inline: calc(var(--gutter) * -1);
}

.hero__stage > * {
  grid-area: 1 / 1;
}

.hero__photo {
  z-index: 1;
  align-self: end;
  justify-self: center;
  width: auto;
  height: 94%;
  max-width: 100%;
  object-fit: contain;
  object-position: bottom;
  filter: saturate(0.9) brightness(0.92);
  /* Fade the bottom of the photo into the page */
  -webkit-mask-image: linear-gradient(to bottom, #000 55%, transparent 96%);
  mask-image: linear-gradient(to bottom, #000 55%, transparent 96%);
}

.hero__eyebrow {
  z-index: 2;
  align-self: start;
  justify-self: center;
  display: inline-flex;
  align-items: center;
  gap: 10px;
  margin-top: clamp(16px, 4vh, 40px);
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
  align-self: start;
  /* Set explicitly: the front copy is a div, so it must not rely on the global h1 styles */
  font-family: var(--font-display);
  display: grid;
  justify-items: center;
  margin-top: clamp(96px, 22vh, 210px);
  padding-inline: var(--gutter);
  font-weight: 800;
  line-height: 0.95;
  letter-spacing: -0.01em;
  text-align: center;
  pointer-events: none;
}

.hero__title--back {
  z-index: 0;
}

.hero__title--front {
  z-index: 2;
}

/* Each layer only shows its own kind of word; the other kind keeps its space but is invisible */
.hero__title--back .word--outline,
.hero__title--front .word--solid {
  visibility: hidden;
}

.line {
  display: block;
  white-space: nowrap;
}

.line--1 {
  font-size: clamp(1.7rem, 6.2vw, 5.6rem);
}

.line--2 {
  font-size: clamp(2.2rem, 8.6vw, 7.8rem);
}

/* Each word slides up from behind its own mask */
.mask {
  display: inline-block;
  overflow: hidden;
  padding-block: 0.04em 0.1em;
  margin-bottom: -0.1em;
  vertical-align: bottom;
}

.mask + .mask {
  margin-left: 0.22em;
}

.word {
  display: inline-block;
}

.word--solid {
  color: var(--fg);
}

.word--outline {
  color: var(--fg);
  filter: url(#text-outline);
}

.hero__bottom {
  z-index: 2;
  align-self: end;
  justify-self: center;
  display: grid;
  justify-items: center;
  gap: 24px;
  max-width: 560px;
  padding: 0 var(--gutter) clamp(24px, 6vh, 56px);
  text-align: center;
}

.hero__intro {
  font-size: clamp(1rem, 2.2vw, 1.15rem);
  text-shadow: 0 2px 16px var(--text-halo), 0 0 2px var(--text-halo);
}

.hero__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
}

.hero__stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, max-content));
  justify-content: center;
  gap: 24px clamp(32px, 6vw, 72px);
  margin-top: 48px;
  text-align: center;
}

@media (max-width: 599px) {
  .hero__stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 819px) {
  .hero__photo {
    height: 90%;
    opacity: 0.9;
  }

  .word--outline {
    filter: url(#text-outline-thin);
  }

  .hero__title {
    margin-top: clamp(80px, 16vh, 140px);
  }
}
</style>
