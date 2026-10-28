# Rak Smey Portfolio

Nuxt 4 + Three.js (TresJS) + GSAP. See `docs/build-guide.md` for the step-by-step plan and `CLAUDE.md` for project rules.

## Run with Docker (Frontend + Backend)

You can run both the Nuxt frontend and Python backend together using Docker (no local Node.js or Python required):

```bash
# Start both frontend and backend
docker compose up -d --build

# View logs
docker compose logs -f

# Stop both services
docker compose down
```

Once started:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000

### Live Development with Docker (Hot Reloading)

If you want live code changes reflected inside the containers without rebuilding:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

---

## Run Locally without Docker (Native)

```bash
npm install
npm run dev        # http://localhost:3000
npm run build      # production build
npm run preview    # test the production build
npx nuxt typecheck # TypeScript check
```

Copy `.env.example` to `.env` and add your Resend key so the contact form can send email.

## Tools API (Docker Only)

If you are running the frontend locally with `npm run dev` and only want the Python tools API in Docker:

```bash
npm run api        # starts only backend-tool-api
npm run api:logs   # watch its logs
npm run api:stop   # stop it
```

| File | What |
| --- | --- |
| `backend-tool-api/main.py` | The app: CORS + both tools |
| `backend-tool-api/remove_bg.py` | Background remover, `POST /remove-bg` (OpenCV, no AI model) |
| `backend-tool-api/video_dl.py` | Video downloader, `/video/...` (yt-dlp + ffmpeg) |

### Deploy the API (Render)

1. Push the repo to GitHub.
2. On [Render](https://render.com): **New → Blueprint**, pick the repo. `render.yaml` creates the API.
3. Copy its URL into the site's Vercel project (Settings → Environment Variables) as `NUXT_PUBLIC_TOOLS_API`, then redeploy the site.
4. If the site isn't on `https://raksmey.dev`, change `ALLOWED_ORIGINS` on Render.

Every push to `main` that changes `backend-tool-api/` redeploys it. The free plan sleeps when idle (the first request then takes ~1 min) and has little CPU and disk: use a paid plan for long or 4K videos. The same `docker-compose.yml` also works on any VPS (`docker compose up -d --build`).

### Video downloader notes

- Sites change often: bump `yt-dlp` in `backend-tool-api/requirements.txt` when downloads start failing.
- **"YouTube is blocking our server"**: YouTube asks servers that make many requests to "confirm you're not a bot". Fix it with cookies from a logged-in browser:
  1. Log in to YouTube in a private window, ideally with a spare Google account (not your main one).
  2. Export the cookies with a browser extension such as "Get cookies.txt LOCALLY" (Netscape format).
  3. Save the file as `backend-tool-api/secrets/cookies.txt` and close the private window. The API picks it up on the next request.
  4. Cookies expire after a while: repeat when the error comes back. The `secrets/` folder is never committed or put in the Docker image.
- No limit on video length or file size (10-hour videos work). 1 hour of 1080p is ~1.5 GB, of 4K ~10 GB. Downloads stop if free space drops below `MIN_FREE_DISK_MB` (default 1024). To add limits, set `MAX_DURATION_MIN` and/or `MAX_FILESIZE_MB`.

## Project structure

```
my-portfolio/
├── app/                      Nuxt frontend
│   ├── pages/                One file per URL: index (home), work/[slug], tools/index, tools/[slug]
│   ├── layouts/              Page frame (nav + footer)
│   ├── components/           Registered by file name, so the folder doesn't change how you use them
│   │   ├── layout/           Nav, footer, intro loader, page curtain, cursor, toasts
│   │   ├── sections/         Home page sections (Hero, About, Work, Tools, Contact)
│   │   ├── ui/               Small reusable pieces (magnetic button, counters, tech cloud, timeline)
│   │   ├── work/             Project card + case study showcase
│   │   ├── contact/          Contact form
│   │   ├── three/            3D face particles (TresJS)
│   │   └── tools/            ToolCard + ToolIcon, then one folder per tool:
│   │       ├── remove-bg/    BackgroundRemover (main) + its parts
│   │       └── video/        VideoDownloader (main) + its parts
│   ├── composables/          Logic shared or kept out of components (useVideoDownload, useBackgroundRemoval…)
│   ├── data/                 All text and content. Edit these, not the components
│   │   └── tools/            Tools list (index.ts) + one text file per tool
│   ├── utils/                Small helpers, auto-imported (format, clipboard, url…)
│   ├── assets/css/main.css   Colours, fonts, shared styles (buttons, inputs)
│   └── shaders/              GLSL for the face particles
├── server/api/               Site backend: contact form (Resend)
├── shared/utils/             Code used by both browser and server (contact validation)
├── public/                   Images and icons served as-is
├── backend-tool-api/         Python backend for the tools (see "Tools API" above)
├── docs/                     Build guide (architecture.md stays local, not in git)
├── Dockerfile                Multi-stage Dockerfile for Nuxt frontend
├── docker-compose.yml        Runs both frontend & backend together
├── docker-compose.dev.yml    Live development override with hot-reloading
└── render.yaml               Optional: deploy backend-tool-api on Render
```

### Adding a new tool

1. Add an entry to `app/data/tools/index.ts` (and its icon to `app/components/tools/ToolIcon.vue`).
2. Put its text in `app/data/tools/<tool>.ts`.
3. Make `app/components/tools/<tool>/` with a main component (and small parts if it grows).
4. Register the main component in `app/pages/tools/[slug].vue`.
5. If it needs a server, add a `<tool>.py` router to `backend-tool-api/` and include it in `main.py`.

## Where to change things

| What | Where |
| --- | --- |
| Name, intro, email, socials, stats | `app/data/profile.ts` |
| Projects and case studies | `app/data/projects.ts` + images in `public/images/work/` |
| Tools list | `app/data/tools/index.ts` |
| Other text (nav, sections, forms) | `app/data/site.ts` |
| Tool text | `app/data/tools/removeBg.ts`, `app/data/tools/video.ts`, `app/data/tools/page.ts` |
| Your face | `public/images/face.png` (512×512, transparent PNG) and `public/images/face-still.webp` |
| Particle density, size, position | `app/components/three/HeroScene.vue` (`DESKTOP` / `MOBILE`) |
| Particle colours, hair detail | `app/composables/useFaceParticles.ts` (`DARK`, `LIGHT`, `TONE_CURVE`) |
| Particle motion (intro, repel, scroll) | `app/shaders/face.ts` |
| Colours and fonts | `app/assets/css/main.css`, fonts in `nuxt.config.ts` |
| Domain for sitemap / share links | `app/data/site.ts` (`url`) |
