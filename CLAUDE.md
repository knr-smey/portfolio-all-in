# Project: Rak Smey Portfolio

## About
Personal portfolio for Rak Smey, a designer & creative developer.
The site shows my work and offers free tools that visitors can use and share.

## Goals
- Impress visitors with a clean, simple design (few effects). 3D is allowed when asked for (three.js, loaded with import() only where it is used, e.g. app/lib/curtain3d.ts).
- Show 3–6 projects, each with its own case study page.
- Offer free tools, each on its own page with a shareable link.
- Share knowledge on /share (roadmaps, tips, news), each post with its own link.
- Load fast and work well on phones.

## Tech stack
- Nuxt 4 (app/ folder structure) as a static build: no Nuxt server, don't add server/ routes. TypeScript, Vue 3 Composition API with <script setup>
- Animation: GSAP + ScrollTrigger, loaded on demand with $loadGsap() (app/plugins/gsap.client.ts)
- Styling: plain CSS with CSS variables (no UI library)
- Images: @nuxt/image (<NuxtImg>), SEO: @nuxtjs/sitemap + @nuxtjs/robots
- Site API: Laravel 13 (backend-laravel/): contact form (Resend), dashboard login (session cookie) and saving, PostgreSQL with Eloquent
- Web server: Caddy (caddy/) serves the built files, sends /api/chart/* to FastAPI and the rest of /api/* to Laravel
- Hosting: Docker (./server.sh), VPS planned
- CI/CD: .github/workflows/ci-cd.yml (checks, then deploys main to the VPS once VPS_HOST is set on GitHub)

## Folder notes
- Components are registered by file name only (pathPrefix: false), e.g.
  app/components/sections/HeroSection.vue → <HeroSection />.
- Component folders: admin/, layout/, sections/, ui/, work/, contact/, share/, tools/<tool>/.
  Each tool has a main component plus small parts; its logic lives in a composable (e.g. useVideoDownload).
- Text content lives in app/data/*.ts, tool text in app/data/tools/<tool>.ts (import with `~/data/...`).
- Form checks are in app/utils/ (contact.ts, timeline.ts) and again in Laravel's FormRequests: change both together.
- The tools' Python backend is backend-tool-api/ (one FastAPI app: main.py + one router per tool), run with `npm run api`.
- The chart's Python backend is backend-chart-api/ (FastAPI + price worker + Telegram bot), run with `npm run chart`.
  Its data is in the same PostgreSQL, in the `chart` schema (backend-chart-api/db.py).
  The browser reaches it as /api/chart/... (caddy/site.caddy).

- Trade Learn (/tools/trade-learn, in the chart's menu) teaches trading with fake money: text in app/data/tools/trade-learn/en/, bot in
  backend-chart-api/learn/. Both read backend-chart-api/learn/markets.json. Guide: docs/trade-learn.md.
  Never edit or delete saved signals, never promise profit. After changing costs or rules, run the backtest again.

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
- Every new /api/admin endpoint goes inside the `auth` group in backend-laravel/routes/web.php.
- Accessible: real buttons and links, visible focus, alt text on images.
