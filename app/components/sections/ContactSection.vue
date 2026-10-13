<script setup lang="ts">
import { profile } from '~/data/profile'
import { sections } from '~/data/site'

const text = sections.contact
const { show } = useToast()

async function copyEmail() {
  if (await copyText(profile.email)) {
    show(text.copied)
    playUiSound('coin')
  }
}
</script>

<template>
  <section id="contact" class="section contact" aria-labelledby="contact-title">
    <p class="eyebrow" data-reveal>{{ text.eyebrow }}</p>
    <h2 id="contact-title" class="contact__title" data-reveal>{{ text.title }}</h2>

    <div class="contact__email" data-reveal>
      <span class="eyebrow">{{ text.emailLabel }}</span>
      <a :href="`mailto:${profile.email}`" class="contact__address">{{ profile.email }}</a>
      <button type="button" class="btn btn--small" @click="copyEmail">{{ text.copyEmail }}</button>
    </div>

    <nav :aria-label="text.socialsLabel" data-reveal>
      <ul class="socials">
        <li v-for="social in profile.socials" :key="social.label">
          <a :href="social.href" target="_blank" rel="noopener noreferrer" class="btn btn--small">{{ social.label }} ↗</a>
        </li>
      </ul>
    </nav>

    <ContactForm data-reveal />
  </section>
</template>

<style scoped>
.contact__title {
  max-width: 820px;
  margin-block: 8px 40px;
  font-size: clamp(2rem, 6vw, 4rem);
  font-weight: 800;
}

.contact__email {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px 16px;
  margin-bottom: 32px;
}

.contact__address {
  font-family: var(--font-display);
  font-size: clamp(1.1rem, 4vw, 1.6rem);
  user-select: all;
  text-decoration-color: var(--line);
  text-underline-offset: 6px;
  overflow-wrap: anywhere;
}

.contact__address:hover {
  text-decoration-color: var(--accent);
}

.socials {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  padding: 0;
  list-style: none;
}
</style>
