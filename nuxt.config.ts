// https://nuxt.com/docs/api/configuration/nuxt-config
const fontsUrl =
  'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Manrope:wght@400;500;600;700&family=Unbounded:wght@400;600;800&display=swap'

export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },

  modules: ['@tresjs/nuxt'],

  css: ['~/assets/css/main.css'],

  // Register components by file name only: sections/HeroSection.vue → <HeroSection />
  components: [{ path: '~/components', pathPrefix: false }],

  app: {
    pageTransition: { name: 'page', mode: 'out-in' },
    head: {
      htmlAttrs: { lang: 'en' },
      title: 'Rak Smey',
      viewport: 'width=device-width, initial-scale=1, viewport-fit=cover',
      meta: [
        { name: 'description', content: 'Designer & creative developer. Portfolio and free tools.' },
        { name: 'theme-color', content: '#0c0e18' },
      ],
      link: [
        { rel: 'preconnect', href: 'https://fonts.googleapis.com' },
        { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' },
        { rel: 'stylesheet', href: fontsUrl },
      ],
    },
  },
})
