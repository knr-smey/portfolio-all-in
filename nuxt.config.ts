// https://nuxt.com/docs/api/configuration/nuxt-config
/// <reference types="node" />
import { defineNuxtConfig } from 'nuxt/config'
import { projects } from './app/data/projects'
import { posts } from './app/data/share'
import { site } from './app/data/site'
import { tools } from './app/data/tools'
import { themeInitScript } from './app/utils/themeInit'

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
    ],
    defaults: { subsets: ['latin'] },
  },

  image: {
    format: ['webp'],
    quality: 80,
  },

  nitro: {
    compressPublicAssets: true,
  },

  routeRules: {
    // The dashboard: only in the browser, never cached, hidden from search engines, not usable inside other sites
    '/admin/**': {
      ssr: false,
      robots: false,
      headers: { 'cache-control': 'no-store', 'x-frame-options': 'DENY', 'referrer-policy': 'no-referrer' },
    },
    '/api/admin/**': { headers: { 'cache-control': 'no-store' } },
    '/_nuxt/**': { headers: { 'cache-control': 'public, max-age=31536000, immutable' } },
    '/cursors/**': { headers: { 'cache-control': 'public, max-age=31536000, immutable' } },
    '/images/**': { headers: { 'cache-control': 'public, max-age=86400, stale-while-revalidate=604800' } },
    '/favicon*': { headers: { 'cache-control': 'public, max-age=86400' } },
  },

  sitemap: {
    exclude: ['/admin/**'],
    urls: [
      ...projects.map((p) => `/work/${p.slug}`),
      ...tools.map((t) => `/tools/${t.slug}`),
      ...posts.map((p) => `/share/${p.slug}`),
    ],
  },

  css: ['~/assets/css/main.css'],

  // Server-only secrets. Read from .env locally and from Vercel env vars in production.
  // They can also be overridden at runtime with NUXT_RESEND_API_KEY etc.
  runtimeConfig: {
    resendApiKey: process.env.RESEND_API_KEY || '',
    contactToEmail: process.env.CONTACT_TO_EMAIL || '',
    // Use onboarding@resend.dev until you verify your own domain in Resend
    contactFromEmail: process.env.CONTACT_FROM_EMAIL || 'Portfolio <onboarding@resend.dev>',
    // Dashboard login (/admin). Written to .env by ./server.sh login
    adminUser: process.env.ADMIN_USER || '',
    adminPasswordHash: process.env.ADMIN_PASSWORD_HASH || '',
    sessionSecret: process.env.SESSION_SECRET || '',
    // true only on your own computer (set by ./server.sh): /admin may create the account
    allowSetup: false,
    // PostgreSQL connection for content saved in the dashboard.
    databaseUrl: process.env.NUXT_DATABASE_URL || 'postgres://portfolio:portfolio_dev@localhost:5432/portfolio',
    // backend-chart-api/ (prices for /tools/chart). Only this server talks to it, never the browser.
    chartApi: process.env.NUXT_CHART_API || 'http://localhost:8001',
    // true behind Caddy: use the visitor address it passes on
    trustProxy: false,
    public: {
      // Tools API (backend-tool-api/): background remover + video downloader.
      // Set NUXT_PUBLIC_TOOLS_API to its deployed URL.
      toolsApi: process.env.NUXT_PUBLIC_TOOLS_API || 'http://localhost:8000',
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
      ],
      // Apply the saved / system theme before the first paint, on every page (the dashboard too)
      script: [{ key: 'theme-init', tagPosition: 'head', innerHTML: themeInitScript }],
      link: [
        { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' },
        { rel: 'icon', type: 'image/png', sizes: '32x32', href: '/favicon-32.png' },
        { rel: 'apple-touch-icon', href: '/apple-touch-icon.png' },
      ],
    },
  },
})
