<script setup lang="ts">
import { profile } from '~/data/profile'

const home = ref(homeDefaults)
// Start downloading the photo with the page itself, so both appear together
useHead({
  link: [{ rel: 'preload', as: 'image', href: home.value.photo, fetchpriority: 'high' }],
})
</script>

<template>
  <section class="hero" aria-labelledby="hero-title">
    <div class="hero__text">
      <p v-if="home.availability" class="hero__status">
        <span class="hero__dot" aria-hidden="true" />
        {{ home.availability }}
      </p>

      <h1 id="hero-title" class="hero__title">
        {{ home.headline }}
        <span class="hero__soft">{{ home.soft }}</span>
      </h1>

      <p class="lead hero__intro">{{ home.intro }}</p>

      <div class="hero__actions">
        <NuxtLink :to="home.primaryLink" class="btn btn--primary">{{ home.primary }}</NuxtLink>
        <NuxtLink :to="home.secondaryLink" class="btn">{{ home.secondary }}</NuxtLink>
      </div>
    </div>

    <div class="hero__photo">
      <!-- A plain <img>: the file is already the right size, so the server has nothing to resize -->
      <img
        :src="home.photo"
        :alt="home.alt"
        :width="profile.photo.width"
        :height="profile.photo.height"
        fetchpriority="high"
        decoding="sync"
      />
    </div>

    <dl class="hero__stats">
      <div v-for="(stat, index) in home.stats" :key="index" class="stat">
        <dt class="stat__label">{{ stat.label }}</dt>
        <dd class="stat__value">{{ stat.value || `${profile.stats[index]?.value}${profile.stats[index]?.suffix ?? ''}` }}</dd>
      </div>
    </dl>
  </section>
</template>

<style scoped>
.hero {
  overflow-wrap: anywhere;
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

.hero__photo img {
  width: auto;
  height: 100%;
  object-fit: contain;
  object-position: bottom;
  -webkit-mask-image: linear-gradient(to bottom, #000 75%, transparent 100%);
  mask-image: linear-gradient(to bottom, #000 75%, transparent 100%);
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
  overflow-wrap: anywhere;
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
