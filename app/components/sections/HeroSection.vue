<script setup lang="ts">
import { profile } from '~/data/profile'

const photoFrame = ref<HTMLElement | null>(null)
const photoReady = ref(false)

function revealPhoto() {
  photoReady.value = true
}

onMounted(() => {
  // The browser can finish a cached image before Vue attaches the load listener.
  const image = photoFrame.value?.querySelector('img')
  if (image?.complete && image.naturalWidth > 0) revealPhoto()
})
</script>

<template>
  <section class="hero" aria-labelledby="hero-title">
    <div class="hero__text">
      <p class="hero__status">
        <span class="hero__dot" aria-hidden="true" />
        {{ profile.availability }}
      </p>

      <h1 id="hero-title" class="hero__title">
        {{ profile.headline.main }}
        <span class="hero__soft">{{ profile.headline.soft }}</span>
      </h1>

      <p class="lead hero__intro">{{ profile.heroIntro }}</p>

      <div class="hero__actions">
        <NuxtLink to="/#work" class="btn btn--primary">{{ profile.ctaWork }}</NuxtLink>
        <NuxtLink to="/tools" class="btn">{{ profile.ctaTools }}</NuxtLink>
      </div>
    </div>

    <div ref="photoFrame" class="hero__photo">
      <div v-if="!photoReady" class="hero__photo-skeleton" aria-hidden="true" />
      <!-- Outline around the cut-out: grows the photo's shape by a few pixels and keeps only that ring.
           The filter area stops at the bottom edge, so there is no line where the photo is cropped. -->
      <svg class="visually-hidden" aria-hidden="true" focusable="false">
        <filter id="photo-outline-dark" x="-5%" y="-5%" width="110%" height="105%" color-interpolation-filters="sRGB">
          <feMorphology in="SourceAlpha" operator="dilate" radius="3" result="thick" />
          <feFlood flood-color="#ffffff" />
          <feComposite in2="thick" operator="in" result="ring" />
          <feMerge>
            <feMergeNode in="ring" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
        <filter id="photo-outline-light" x="-5%" y="-5%" width="110%" height="105%" color-interpolation-filters="sRGB">
          <feMorphology in="SourceAlpha" operator="dilate" radius="3" result="thick" />
          <feFlood flood-color="#b04c2a" />
          <feComposite in2="thick" operator="in" result="ring" />
          <feMerge>
            <feMergeNode in="ring" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </svg>
      <NuxtImg
        :src="profile.photo.src"
        :alt="profile.photo.alt"
        :width="profile.photo.width"
        :height="profile.photo.height"
        sizes="xs:90vw md:460px"
        fetchpriority="high"
        preload
        :class="{ 'is-ready': photoReady }"
        class="hero-photo-image"
        @load="revealPhoto"
      />
    </div>

    <dl class="hero__stats">
      <div v-for="stat in profile.stats" :key="stat.label" class="stat">
        <dt class="stat__label">{{ stat.label }}</dt>
        <dd class="stat__value">{{ stat.value }}{{ stat.suffix }}</dd>
      </div>
    </dl>
  </section>
</template>

<style scoped>
.hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 48px;
  padding-block: clamp(12px, 2vw, 24px) clamp(64px, 10vw, 112px);
}

.hero__text {
  display: grid;
  align-content: center;
  justify-items: start;
  gap: 24px;
}

.hero__status {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 6px 14px 6px 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  color: var(--muted);
  font-size: 0.85rem;
}

.hero__dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--success);
}

.hero__title {
  max-width: 16ch;
  font-size: clamp(2rem, 5.2vw, 3.3rem);
  line-height: 1.1;
}

.hero__soft {
  color: var(--muted);
}

.hero__intro {
  max-width: 46ch;
}

.hero__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 8px;
}

/* Cut-out portrait with a white outline, fading out at the bottom */
.hero__photo {
  position: relative;
  display: grid;
  align-items: end;
  justify-items: center;
  aspect-ratio: 4 / 5;
  max-height: 560px;
}

.hero__photo-skeleton {
  position: absolute;
  inset: 8% 8% 0;
  overflow: hidden;
  border-radius: 48% 48% 10% 10%;
  background: var(--surface-2);
  -webkit-mask-image: linear-gradient(to bottom, #000 75%, transparent 100%);
  mask-image: linear-gradient(to bottom, #000 75%, transparent 100%);
}

.hero__photo-skeleton::after {
  position: absolute;
  inset: 0;
  background: linear-gradient(100deg, transparent 20%, rgb(255 255 255 / 8%) 45%, transparent 70%);
  background-size: 220% 100%;
  animation: photo-shimmer 1.6s ease-in-out infinite;
  content: '';
}

.hero__photo img {
  position: relative;
  z-index: 1;
  width: auto;
  height: 100%;
  object-fit: contain;
  object-position: bottom;
  opacity: 0;
  transition: opacity 240ms ease;
  -webkit-mask-image: linear-gradient(to bottom, #000 75%, transparent 100%);
  mask-image: linear-gradient(to bottom, #000 75%, transparent 100%);
}

.hero__photo img.is-ready {
  opacity: 1;
}

@keyframes photo-shimmer {
  to { background-position: -220% 0; }
}

@media (prefers-reduced-motion: reduce) {
  .hero__photo-skeleton::after { animation: none; }
  .hero__photo img { transition: none; }
}

.hero__stats {
  display: grid;
  /* One equal column per stat, however many there are */
  grid-auto-flow: column;
  grid-auto-columns: minmax(0, 1fr);
  gap: 16px;
  border-top: 1px solid var(--line);
}

.stat {
  display: flex;
  flex-direction: column-reverse;
  /* Numbers line up at the top even when a label wraps to two lines */
  justify-content: flex-end;
  gap: 4px;
  padding: 24px 0;
}

.stat__value {
  font-family: var(--font-display);
  font-size: clamp(1.6rem, 4vw, 2.2rem);
  font-weight: 600;
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
}

.stat__label {
  color: var(--muted);
  font-size: 0.875rem;
}

@media (min-width: 820px) {
  .hero {
    grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr);
    column-gap: clamp(40px, 6vw, 80px);
  }

  .hero__photo {
    max-height: none;
  }

  .hero__stats {
    grid-column: 1 / -1;
    gap: 0;
  }

  .stat + .stat {
    padding-left: 24px;
    border-left: 1px solid var(--line);
  }
}
</style>
