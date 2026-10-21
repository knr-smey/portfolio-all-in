# Project: Rak Smey Portfolio

## About
Personal portfolio for Rak Smey, a designer & creative developer.
The site shows my work and offers free tools that visitors can use and share.

## Goals
- Impress visitors with a 3D particle portrait of my face built with Three.js.
- Show 3–6 projects, each with its own case study page.
- Offer free tools, each on its own page with a shareable link.
- Load fast and work well on phones.

## Tech stack
- Nuxt 4 (app/ folder structure), TypeScript, Vue 3 Composition API with <script setup>
- 3D: three + @tresjs/nuxt (TresJS v5)
- Animation: GSAP + ScrollTrigger (registered in app/plugins/gsap.client.ts)
- Styling: plain CSS with CSS variables (no UI library)
- Images: @nuxt/image (<NuxtImg>), SEO: @nuxtjs/sitemap + @nuxtjs/robots
- Contact email: Resend (server/api/contact.post.ts)
- Hosting: Vercel

## Folder notes
- Components are registered by file name only (pathPrefix: false), e.g.
  app/components/sections/HeroSection.vue → <HeroSection />.
- Component folders: layout/, sections/, ui/, work/, contact/, three/, tools/<tool>/.
  Each tool has a main component plus small parts; its logic lives in a composable (e.g. useVideoDownload).
- Text content lives in app/data/*.ts, tool text in app/data/tools/<tool>.ts (import with `~/data/...`).
- Validation shared by client and server lives in shared/utils/.
- The tools' Python backend is backend-tool-api/ (one FastAPI app: main.py + one router per tool), run with `npm run api`.

## Design tokens
- Background #0c0e18, surface #141729, surface-2 #1b1f35, line #2a2f4b
- Text #eceaf4, muted text #9c9cb8
- Accent cyan #8fe3ff, violet #b9a6ff, warm peach #ffb38a
- Fonts (Google Fonts, self-hosted by @nuxt/fonts): Unbounded (headings), Manrope (body), JetBrains Mono (labels, code)
- Dark and light themes (tokens in main.css; light overrides under :root[data-theme="light"]). Use CSS variables, never hard-coded colours. Rounded corners 18px for cards, 999px for buttons.

## Rules
- Mobile first. Must work at 375px wide with no horizontal scroll.
- Respect prefers-reduced-motion: no big animations, show a still image instead of 3D.
- 3D scene must load after the page text (lazy, client only), never block first paint.
- Keep components small. One component per file.
- Keep all text content in /data files, not hard-coded in components.
- Accessible: real buttons and links, visible focus, alt text on images.
