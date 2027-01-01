// https://nuxt.com/docs/api/configuration/nuxt-config
/// <reference types="node" />
import { defineNuxtConfig } from 'nuxt/config'
import { projects } from './app/data/projects'
import { posts } from './app/data/share'
import { site } from './app/data/site'
import { tools } from './app/data/tools'
import { lessons } from './app/data/tools/trade-learn/en/lessons'
import { themeInitScript } from './app/utils/themeInit'
import { version } from './package.json'

export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: false },

  modules: ['@nuxt/fonts', '@nuxt/image', '@nuxtjs/sitemap', '@nuxtjs/robots'],

  // Used by the sitemap and robots modules. Change url when you buy your domain.
  site: {
    url: site.url,
    name: site.name,
  },

  // Google Fonts are downloaded at build time and served from this site.
  // Preload only critical above-the-fold weights to eliminate render-blocking network contention.
  fonts: {
    families: [
      // Headings use 600 (the hero title), so only that weight is preloaded
      { name: 'Unbounded', provider: 'google', weights: [600], preload: true },
      { name: 'Unbounded', provider: 'google', weights: [400] },
      { name: 'Manrope', provider: 'google', weights: [400, 600], preload: true },
      { name: 'Manrope', provider: 'google', weights: [500, 700] },
      { name: 'JetBrains Mono', provider: 'google', weights: [400, 500] },
      // Khmer text (the chart tool): only downloaded when a page shows Khmer letters
      { name: 'Kantumruy Pro', provider: 'google', weights: [400, 500, 600, 700], styles: ['normal'], subsets: ['khmer', 'latin'] },
    ],
    defaults: { subsets: ['latin'] },
  },

  image: {
    format: ['webp'],
    quality: 80,
  },

  // `npm run build` makes plain files (.output/public): no Nuxt server. Caddy serves them and adds
  // the cache rules (caddy/site.caddy).
  nitro: {
    preset: 'static',
    compressPublicAssets: true,
    prerender: { crawlLinks: true, routes: ['/', '/admin'] },
  },

  // Only for `npm run dev`: the same addresses as Caddy uses
  $development: {
    nitro: {
      devProxy: {
        '/api/chart': { target: `${process.env.DEV_CHART_API || 'http://localhost:8001'}/api/chart` }, // backend-chart-api (FastAPI)
        '/api': { target: `${process.env.DEV_LARAVEL_API || 'http://localhost:8002'}/api` }, // backend-laravel
      },
    },
  },

  routeRules: {
    // The dashboard: only in the browser, hidden from search engines
    '/admin/**': { ssr: false, robots: false },
  },

  sitemap: {
    exclude: ['/admin/**'],
    urls: [
      ...projects.map((p) => `/work/${p.slug}`),
      ...tools.map((t) => `/tools/${t.slug}`),
      ...lessons.map((l) => `/tools/trade-learn/lessons/${l.slug}`),
      ...posts.map((p) => `/share/${p.slug}`),
    ],
  },

  css: ['~/assets/css/main.css'],

  // Built into the pages, so nothing secret here. Secrets are in Laravel and Python only.
  runtimeConfig: {
    public: {
      // Tools API (backend-tool-api/): background remover + video downloader.
      // Set NUXT_PUBLIC_TOOLS_API to its deployed URL before building.
      toolsApi: process.env.NUXT_PUBLIC_TOOLS_API || 'http://localhost:8000',
      // Shown in the footer, to see which version is live. ./server.sh fills in the commit.
      version,
      commit: process.env.NUXT_PUBLIC_COMMIT || '',
    },
  },

  // Register components by file name only: sections/HeroSection.vue → <HeroSection />
  components: [{ path: '~/components', pathPrefix: false }],

  app: {
    // No page transition: pages swap instantly for a calm, simple feel
    pageTransition: false,
    head: {
      htmlAttrs: { lang: 'en' },
      title: 'Rak Smey',
      viewport: 'width=device-width, initial-scale=1, viewport-fit=cover',
      meta: [
        { name: 'description', content: site.description },
        { name: 'theme-color', content: '#1f1e1d' },
        // Opens like an app when added to an iPhone's home screen
        { name: 'apple-mobile-web-app-capable', content: 'yes' },
        { name: 'apple-mobile-web-app-title', content: site.name },
      ],
      // Apply the saved / system theme before the first paint, on every page (the dashboard too)
      script: [
        { key: 'theme-init', tagPosition: 'head', innerHTML: themeInitScript },
      ],
      link: [
      ],
    },
  },
})
