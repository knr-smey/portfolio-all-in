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

## Tools API (Docker)

The background remover and video downloader use one small Python app in `backend-tool-api/`, run in Docker (no Python install needed, just Docker Desktop). Local URL: http://localhost:8000

| File | What |
| --- | --- |
| `backend-tool-api/main.py` | The app: CORS + both tools |
| `backend-tool-api/remove_bg.py` | Background remover, `POST /remove-bg` (OpenCV, no AI model) |
| `backend-tool-api/video_dl.py` | Video downloader, `/video/...` (yt-dlp + ffmpeg) |

```bash
npm run api        # build + start (run again after changing a .py file)
npm run api:logs   # watch its logs
npm run api:stop   # stop it
```

It restarts by itself whenever Docker Desktop is running, so after the first `npm run api` you only need `npm run dev`.

### Deploy the API (Render)

1. Push the repo to GitHub.
2. On [Render](https://render.com): **New → Blueprint**, pick the repo. `render.yaml` creates the API.
3. Copy its URL into the site's Vercel project (Settings → Environment Variables) as `NUXT_PUBLIC_TOOLS_API`, then redeploy the site.
4. If the site isn't on `https://raksmey.dev`, change `ALLOWED_ORIGINS` on Render.

Every push to `main` that changes `backend-tool-api/` redeploys it. The free plan sleeps when idle (the first request then takes ~1 min) and has little CPU and disk: use a paid plan for long or 4K videos. The same `docker-compose.yml` also works on any VPS (`docker compose up -d --build`).

### Video downloader notes

- Sites change often: bump `yt-dlp` in `backend-tool-api/requirements.txt` when downloads start failing.
- YouTube often blocks server traffic; a `cookies.txt` (set `COOKIES_FILE`) helps.
- No limit on video length or file size (10-hour videos work). 1 hour of 1080p is ~1.5 GB, of 4K ~10 GB. Downloads stop if free space drops below `MIN_FREE_DISK_MB` (default 1024). To add limits, set `MAX_DURATION_MIN` and/or `MAX_FILESIZE_MB`.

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
