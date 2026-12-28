# Project: Rak Smey Portfolio

## About
Personal portfolio for Rak Smey, a designer & creative developer.
The site shows my work and offers free tools that visitors can use and share.

## Goals
- Impress visitors with a clean, simple design (no 3D, few effects).
- Show 3–6 projects, each with its own case study page.
- Offer free tools, each on its own page with a shareable link.
- Share knowledge on /share (roadmaps, tips, news), each post with its own link.
- Load fast and work well on phones.

## Tech stack
- Nuxt 4 (app/ folder structure), TypeScript, Vue 3 Composition API with <script setup>
- Animation: GSAP + ScrollTrigger, loaded on demand with $loadGsap() (app/plugins/gsap.client.ts)
- Styling: plain CSS with CSS variables (no UI library)
- Images: @nuxt/image (<NuxtImg>), SEO: @nuxtjs/sitemap + @nuxtjs/robots
- Contact email: Resend (server/api/contact.post.ts)
- Dashboard (/admin): one login (h3 sealed session), content in PostgreSQL via pg (server/utils/content.ts)
- Hosting: Docker (./server.sh), VPS planned
- CI/CD: .github/workflows/ci-cd.yml (checks, then deploys main to the VPS once VPS_HOST is set on GitHub)

## Folder notes
- Components are registered by file name only (pathPrefix: false), e.g.
  app/components/sections/HeroSection.vue → <HeroSection />.
- Component folders: admin/, layout/, sections/, ui/, work/, contact/, share/, tools/<tool>/.
  Each tool has a main component plus small parts; its logic lives in a composable (e.g. useVideoDownload).
- Text content lives in app/data/*.ts, tool text in app/data/tools/<tool>.ts (import with `~/data/...`).
- Validation shared by client and server lives in shared/utils/.
- The tools' Python backend is backend-tool-api/ (one FastAPI app: main.py + one router per tool), run with `npm run api`.
- The chart's Python backend is backend-chart-api/ (Flask API + price worker + Telegram bot), run with `npm run chart`.
  Its data is in the same PostgreSQL, in the `chart` schema (backend-chart-api/db.py).
  The browser reaches it only through server/api/chart/[view].get.ts.

## Design tokens
- Warm neutrals with one orange accent. Dark / light values:
- Background #1f1e1d / #faf9f5, surface #282725 / #ffffff, surface-2 #2b2a27 / #f0eee6, line #403e3a / #dedbd0
- Text #f5f4ee / #1f1e1d, muted text #aba89e / #65635b
- Accent orange #d97757 / #b04c2a (links, main buttons, selected), amber #e5b567 / #8a5a0c (small notes)
- Fonts (Google Fonts, self-hosted by @nuxt/fonts): Unbounded (headings), Manrope (body), JetBrains Mono (labels, code)
- Dark and light themes (tokens in main.css; light overrides under :root[data-theme="light"]). Use CSS variables, never hard-coded colours. Rounded corners 18px for cards, 999px for buttons.

## Rules
- Mobile first. Must work at 375px wide with no horizontal scroll.
- Respect prefers-reduced-motion: no big animations.
- Keep components small. One component per file.
- Keep all text content in /data files, not hard-coded in components.
- Every /api/admin endpoint uses defineAdminHandler (server/utils/adminAuth.ts), so it checks the login itself.
- Accessible: real buttons and links, visible focus, alt text on images.
