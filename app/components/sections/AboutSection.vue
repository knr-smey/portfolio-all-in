<script setup lang="ts">
import { about } from '~/data/about'
</script>

<template>
  <section id="about" class="section about" aria-labelledby="about-title">
    <p class="eyebrow" data-reveal>{{ about.eyebrow }}</p>
    <h2 id="about-title" class="section-title about__title" data-reveal>{{ about.title }}</h2>

    <div class="about__intro">
      <div class="about__bio" data-reveal>
        <p v-for="(paragraph, i) in about.bio" :key="i">{{ paragraph }}</p>
        <a v-if="about.cvUrl" :href="about.cvUrl" class="btn btn--primary about__cv" download>
          {{ about.cvLabel }} ↓
        </a>
        <TechCloud :label="about.techTitle" />
      </div>

      <div class="card skills" data-reveal>
        <h3 class="skills__title">{{ about.skillsTitle }}</h3>
        <div v-for="group in about.skills" :key="group.title" class="skills__group">
          <p class="eyebrow">{{ group.title }}</p>
          <ul class="skills__list">
            <li v-for="skill in group.skills" :key="skill" class="skill">{{ skill }}</li>
          </ul>
        </div>
      </div>
    </div>

    <div class="about__timelines">
      <TimelineList :title="about.experienceTitle" :entries="about.experience" heading-id="about-experience" />
      <TimelineList :title="about.educationTitle" :entries="about.education" heading-id="about-education" />
    </div>
  </section>
</template>

<style scoped>
.about__title {
  max-width: 820px;
}

.about__intro {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.1fr);
  gap: 32px;
  align-items: start;
}

.about__bio {
  display: grid;
  gap: 16px;
  color: var(--muted);
  font-size: 1.1rem;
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
  gap: 20px;
  padding: clamp(20px, 3vw, 28px);
}

.skills__title {
  font-size: 1.2rem;
}

.skills__group {
  display: grid;
  gap: 10px;
}

.skills__list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 0;
  list-style: none;
}

.skill {
  padding: 6px 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius-pill);
  background: var(--surface-2);
  font-size: 0.9rem;
  transition: border-color 0.2s, color 0.2s;
}

.skill:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.about__timelines {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 48px;
  margin-top: 64px;
}

@media (max-width: 819px) {
  .about__intro,
  .about__timelines {
    grid-template-columns: minmax(0, 1fr);
  }

  .about__timelines {
    gap: 40px;
    margin-top: 48px;
  }
}
</style>
