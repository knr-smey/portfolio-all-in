<script setup lang="ts">
import { about } from '~/data/about'
import type { Timelines } from '~/utils/timeline'

// The page is built with the text in about.ts, then shows what was saved in the dashboard (/admin)
const timelines = ref<Timelines>({ experience: about.experience, education: about.education })
onMounted(async () => {
  try {
    timelines.value = await fetchTimelines()
  } catch {
    // Keep the built-in text
  }
})
</script>

<template>
  <section id="about" class="section" aria-labelledby="about-title">
    <header class="section-head" data-reveal>
      <p class="eyebrow">{{ about.eyebrow }}</p>
      <h2 id="about-title" class="section-title">{{ about.title }}</h2>
    </header>

    <div class="about__intro">
      <div class="about__bio" data-reveal>
        <p v-for="(paragraph, i) in about.bio" :key="i">{{ paragraph }}</p>
        <a v-if="about.cvUrl" :href="about.cvUrl" class="btn about__cv" download>{{ about.cvLabel }} ↓</a>
      </div>

      <div class="skills" data-reveal>
        <h3 class="visually-hidden">{{ about.skillsTitle }}</h3>
        <div v-for="group in about.skills" :key="group.title" class="skills__group">
          <p class="skills__title">{{ group.title }}</p>
          <p class="skills__list">{{ group.skills.join(' · ') }}</p>
        </div>
      </div>
    </div>

    <TechCloud :label="about.techTitle" data-reveal />

    <div class="about__timelines">
      <TimelineList :title="about.experienceTitle" :entries="timelines.experience" heading-id="about-experience" />
      <TimelineList :title="about.educationTitle" :entries="timelines.education" heading-id="about-education" />
    </div>
  </section>
</template>

<style scoped>
.about__intro {
  display: grid;
  gap: 48px;
}

.about__bio {
  display: grid;
  gap: 16px;
  max-width: 60ch;
  color: var(--muted);
  font-size: 1.05rem;
}

.about__bio p:first-child {
  color: var(--fg);
}

.about__cv {
  justify-self: start;
  margin-top: 8px;
}

.skills {
  display: grid;
  align-content: start;
}

.skills__group {
  display: grid;
  gap: 4px;
  padding-block: 16px;
  border-top: 1px solid var(--line);
}

.skills__group:last-child {
  border-bottom: 1px solid var(--line);
}

.skills__title {
  font-size: 0.875rem;
  font-weight: 600;
}

.skills__list {
  color: var(--muted);
  font-size: 0.95rem;
}

.about__timelines {
  display: grid;
  gap: 64px;
  margin-top: clamp(64px, 10vw, 112px);
}

@media (min-width: 820px) {
  .about__intro {
    grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
    gap: clamp(40px, 6vw, 80px);
  }
}
</style>
