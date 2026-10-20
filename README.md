# Rak Smey Portfolio

Nuxt 4 + Three.js (TresJS) + GSAP. See `Build_Guide.md` for the step-by-step plan and `CLAUDE.md` for project rules.

## Run it

```bash
npm install
npm run dev        # http://localhost:3000
npm run build      # production build
npm run preview    # test the production build
npx nuxt typecheck # TypeScript check
```

Copy `.env.example` to `.env` and add your Resend key so the contact form can send email.

The **Background remover** tool uses a small Python API in `remove-bg-api/` (OpenCV, no AI model). Run it next to `npm run dev`:

```bash
cd remove-bg-api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

To deploy it, create a second Vercel project with **Root Directory** `remove-bg-api` (Vercel detects FastAPI), set `ALLOWED_ORIGINS=https://raksmey.dev` there, then set `NUXT_PUBLIC_REMOVE_BG_API` to its URL in the site's Vercel project.

## Where to change things

| What | Where |
| --- | --- |
| Name, intro, email, socials, stats | `app/data/profile.ts` |
| Projects and case studies | `app/data/projects.ts` + images in `public/images/work/` |
| Tools list | `app/data/tools.ts` |
| Estimate prices | `app/data/pricing.ts` |
| Other text (nav, sections, forms) | `app/data/site.ts`, `app/data/toolText.ts` |
| Your face | `public/images/face.png` (512×512, transparent PNG) and `public/images/face-still.webp` |
| Particle density, size, position | `app/components/three/HeroScene.vue` (`DESKTOP` / `MOBILE`) |
| Particle colours, hair detail | `app/composables/useFaceParticles.ts` (`DARK`, `LIGHT`, `TONE_CURVE`) |
| Particle motion (intro, repel, scroll) | `app/shaders/face.ts` |
| Colours and fonts | `app/assets/css/main.css`, fonts in `nuxt.config.ts` |
| Domain for sitemap / share links | `app/data/site.ts` (`url`) |
