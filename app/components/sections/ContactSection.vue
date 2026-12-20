<script setup lang="ts">
import { profile } from '~/data/profile'
import { sections } from '~/data/site'

const text = sections.contact
const { show } = useToast()

async function copyEmail() {
  if (await copyText(profile.email)) show(text.copied)
}
</script>

<template>
  <section id="contact" class="section contact" aria-labelledby="contact-title">
    <div class="contact__info" data-reveal>
      <p class="eyebrow">{{ text.eyebrow }}</p>
      <h2 id="contact-title" class="section-title">{{ text.title }}</h2>

      <div class="contact__email">
        <span class="muted">{{ text.emailLabel }}</span>
        <a :href="`mailto:${profile.email}`" class="contact__address">{{ profile.email }}</a>
        <button type="button" class="btn btn--small" @click="copyEmail">{{ text.copyEmail }}</button>
      </div>

      <nav :aria-label="text.socialsLabel">
        <ul class="socials">
          <li v-for="social in profile.socials" :key="social.label">
            <a :href="social.href" target="_blank" rel="noopener noreferrer">{{ social.label }} ↗</a>
          </li>
        </ul>
      </nav>
    </div>

    <ContactForm data-reveal />
  </section>
</template>

<style scoped>
.contact {
  display: grid;
  gap: 56px;
}

.contact__info {
  display: grid;
  align-content: start;
  justify-items: start;
  gap: 12px;
}

.contact__email {
  display: grid;
  justify-items: start;
  gap: 8px;
  margin-top: 24px;
}

.contact__address {
  font-family: var(--font-display);
  font-size: clamp(1.05rem, 3vw, 1.35rem);
  text-decoration: none;
  overflow-wrap: anywhere;
  transition: color 0.2s;
}

.contact__address:hover {
  color: var(--accent);
}

.contact__email .btn {
  margin-top: 8px;
}

.socials {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 24px;
  margin-top: 24px;
  padding: 0;
  list-style: none;
}

.socials a {
  color: var(--muted);
  font-size: 0.95rem;
  text-decoration: none;
  transition: color 0.2s;
}

.socials a:hover {
  color: var(--fg);
}

@media (min-width: 820px) {
  .contact {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.2fr);
    gap: clamp(40px, 6vw, 80px);
  }
}
</style>
