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

## Third-party licences

The **Background remover** tool uses [`@imgly/background-removal`](https://github.com/imgly/background-removal-js), licensed under **AGPL-3.0**. Because the site serves it publicly, this repository's source code must stay publicly available (for example a public GitHub repo). The AI model and WASM files are downloaded by the visitor's browser from IMG.LY's CDN on first use; images are processed locally and never uploaded.
