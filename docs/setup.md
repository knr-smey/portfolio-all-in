# Setup guide

How to run, deploy and change the project. For a short summary, see the [README](../README.md).

## Run everything (one command)

```bash
./server.sh start
```

This starts the website, Laravel, Python and PostgreSQL in Docker (it opens Docker Desktop on a Mac if needed). The database is kept in a Docker volume and survives container restarts. On a Mac, also turn on "Start Docker Desktop when you sign in" in Docker's settings.

- **Website**: http://localhost:3000
- **Tools API**: http://localhost:8000

| Command | What it does |
| --- | --- |
| `./server.sh start` | Start everything, including PostgreSQL. Run it again after changing code or `.env` |
| `./server.sh update` | Get the newest code from GitHub, rebuild, restart |
| `./server.sh login` | Change your dashboard login, or set it on a VPS |
| `./server.sh status` / `logs` | See what's running / see the logs |
| `./server.sh restart` / `stop` | Restart / stop everything |
| `./server.sh clean` | Free disk space by removing old image layers |

The first start creates `.env`. Fill in `RESEND_API_KEY` and `CONTACT_TO_EMAIL` there so the contact form can send email.

### On a VPS (with your domain and HTTPS)

1. In your domain's DNS, point `raksmey.tech`, `www.raksmey.tech` and `api.raksmey.tech` to the VPS IP.
2. On the VPS, `git clone` the project, go into its folder and run `./server.sh start`. It installs Docker if needed and asks for your domain.

With `DOMAIN` set in `.env`, Caddy gets and renews the HTTPS certificates (`docker-compose.prod.yml`, `caddy/vps.caddy`). Only ports 80 and 443 are open to the internet.

### If the VPS already uses Nginx

Keep it. Nginx does the domain and HTTPS, and passes visitors on to this project. Your other websites on the server are not touched.

1. Do the two steps above. `./server.sh start` sees that Nginx is running and saves `WEB_SERVER=nginx` in `.env`. The site then listens only inside the server, on ports 13000 (site) and 18000 (tools).
2. In the project folder, add the site to Nginx and check the config:

   ```bash
   cp nginx/raksmey.tech.conf /etc/nginx/sites-available/raksmey.tech
   ln -s /etc/nginx/sites-available/raksmey.tech /etc/nginx/sites-enabled/
   nginx -t && systemctl reload nginx
   ```

3. Get the HTTPS certificate (renews by itself):

   ```bash
   apt install -y certbot python3-certbot-nginx
   certbot --nginx -d raksmey.tech -d www.raksmey.tech -d api.raksmey.tech
   ```

### Automatic deploy (GitHub Actions)

`.github/workflows/ci-cd.yml` runs on every push to `main` and every pull request:

1. **Checks** (at the same time): website types and build, Laravel tests, chart tests, the tools API builds and removes the background of a photo, `server.sh` and Docker Compose files are valid.
2. **Deploy**: only for `main`, and only if every check passed. GitHub logs in to the VPS and runs `./server.sh update <commit>`.

If a check fails, the live site stays as it is. The deploy is skipped until you do this once, after the VPS setup above works:

1. On your Mac, make a key only for this: `ssh-keygen -t ed25519 -N "" -C github-deploy -f ~/.ssh/portfolio_deploy`
2. On the VPS, add this as **one line** to `~/.ssh/authorized_keys`. Change the path to your project folder, and paste the content of `portfolio_deploy.pub` at the end. The key can then only update the site, nothing else:

   ```
   restrict,command="/root/portfolio/server.sh update \"$SSH_ORIGINAL_COMMAND\"" ssh-ed25519 AAAA... github-deploy
   ```

3. On GitHub, in **Settings → Secrets and variables → Actions**:

   | Tab | Name | Value |
   | --- | --- | --- |
   | Secrets | `VPS_SSH_KEY` | Everything in `~/.ssh/portfolio_deploy` (the file without `.pub`) |
   | Secrets | `VPS_KNOWN_HOSTS` | What `ssh-keyscan -t ed25519 YOUR_VPS_IP` prints on your Mac |
   | Variables | `VPS_HOST` | The VPS IP. This turns deploying on; delete it to turn deploying off |
   | Variables | `VPS_USER` | Only if it isn't `root`. This user must be able to run Docker without a password |

- The footer shows the version and commit that are live, e.g. `v1.1.0 · f791af4`. The commit changes on every deploy. For a new version, run `npm version minor --no-git-tag-version` (or `patch` for a small fix) before committing.
- Settings in `.env` never go through GitHub. Change them on the VPS, then run `./server.sh start`.
- To undo a bad change: `git revert <commit>` and push. The old version is checked and deployed the same way.

### Deploy messages in Telegram (optional)

After every deploy to the VPS, GitHub can send you a Telegram message: ✅ live, ❌ failed (with the name of the failed check), or ⚠️ stopped.

The messages go to one topic of a Telegram group, and nowhere else.

1. Make a bot with **@BotFather** (`/newbot`), or use one you already have, and add it to the group.
2. In the topic, copy the link of any message: `https://t.me/c/<group>/<topic>/<message>`.
3. On GitHub: **Settings → Secrets and variables → Actions → Secrets → New repository secret**. Add:
   - `DEPLOY_TELEGRAM_TOKEN`: the token from BotFather
   - `TEL_DEPLOY_CHAT_ID`: `-100` followed by the group number
   - `TEL_DEPLOY_TOPIC_ID`: the topic number (the middle one)

To check the secrets without a deploy: **Actions → Telegram test → Run workflow**.

If one of these secrets is missing, no message is sent and the deploy works as before. Use your own chat, not the Trade Learn channel.

### Dashboard (`/admin`)

Use the [content dashboard](content-database.md) to edit your portfolio. Open View site after saving to check the public result.

1. Open http://localhost:3000/admin. The first time, it asks you to create your account. There is only one, with no sign-up.
2. Forgot the password, or want to change it? Run `./server.sh login` (this logs out every device).

Creating the account in the browser only works on your Mac. On the VPS, run `./server.sh login` to create or change the dashboard account.

- Back up the `postgres_data` and `portfolio_media` volumes together. PostgreSQL stores account and content records. The media volume holds uploaded files. With the `CLOUDINARY_...` keys in `.env`, new images go to Cloudinary instead (folder `portfolio-local` on your Mac, `portfolio` on the VPS); the CV stays in the media volume. For Nginx deployments, install the updated main-site request size limit from `nginx/raksmey.tech.conf` to support 8 MB uploads.
- 5 wrong passwords from one address block it for 15 minutes. Changing the password logs out every device.

### Laravel API (`backend-laravel/`)

| Address | What | Code |
| --- | --- | --- |
| `GET /api/content` | Published public content and file placements | `ContentController` |
| `GET /api/media/{id}` | Published uploads | `MediaController` |
| `GET /api/timeline` | Experience and education | `TimelineController` |
| `POST /api/contact` | Contact form, sent with Resend | `ContactController` |
| `/api/admin/...` | Login, logout, saving | `Admin/` controllers, `routes/web.php` |

To add something to the dashboard: a migration and model, a FormRequest for the checks, a controller, and a route inside the `auth` group in `routes/web.php`. New migrations run by themselves on `./server.sh start`.

- Settings come from the main `.env` through `docker-compose.yml`.
- Artisan: `docker compose exec laravel php artisan ...`
- Tests, without PHP on your Mac (the first line only once):

  ```bash
  cd backend-laravel
  docker run --rm -v "$PWD:/app" composer:2 composer install --no-scripts
  docker run --rm -v "$PWD:/app" -e APP_KEY=base64:$(openssl rand -base64 32) composer:2 php artisan test
  ```

### Live changes while coding

`npm run docker:dev` runs everything in Docker and shows code changes without rebuilding (Vue, Laravel and the tools API).

---

## Run Locally without Docker (Native)

```bash
npm install
npm run dev        # http://localhost:3000
npm run build      # makes the website files in .output/public
npx nuxt typecheck # TypeScript check
```

The dashboard, contact form and chart need their backends: `npm run laravel` and `npm run chart` (run `./server.sh start` once before, it creates the keys in `.env`). `npm run dev` sends `/api/...` to them, like Caddy does.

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
| `backend-tool-api/remove_bg.py` | Background remover, `POST /remove-bg` (ISNet AI model on the CPU, needs about 1.5 GB of free memory) |
| `backend-tool-api/video_dl.py` | Video downloader, `/video/...` (yt-dlp + ffmpeg) |

## Trade Learn (`/tools/trade-learn`)

Lessons, calculator, results and a paper-trading bot. It has its own guide: [trade-learn.md](trade-learn.md).

## Chart (`/tools/chart`)

Live Bitcoin and gold charts, moved here from the S_vipheas project. `backend-chart-api/` runs as three Docker services. They keep their data in the site's PostgreSQL, in its own `chart` schema:

| Service | What it does |
| --- | --- |
| `chart-api` | Prices, signals, backtest and analysis. Caddy sends `/api/chart/...` to it (`caddy/site.caddy`) |
| `chart-worker` | Real-time prices (Bitcoin from Binance, gold from Finnhub), and keeps the data fresh |
| `chart-alerts` | The Telegram signal bots, one for Bitcoin and one for gold |

- `./server.sh start` runs all of it. With `npm run dev`, start the chart's backend with `npm run chart`.
- Bitcoin needs no key. `FINNHUB_API_KEY` (free, for real-time gold) allows **one** connection: don't run the worker on your Mac and the VPS at the same time.
- **Signal bots:** set them up in the dashboard (`/admin` → Signal bots): token, chat, topic (optional, for groups with topics), timeframe, language and how many signals a day. Changes work within a minute. The settings are in the `signal_bots` table; the token and chat ID are encrypted there (AES-256, with a random salt for each value). Opening them needs `BOT_KEY` from `.env`, which `./server.sh start` makes once. Keep a copy of it, but not next to the database backups. If it is lost, enter the tokens and chats again.
- A bot set up in `.env` before (`TELEGRAM_TOKEN`) is copied to the dashboard once. After that only the dashboard counts.
- Turn a bot on in one place only (Mac or VPS): each has its own database, so both would send every signal.
- It is a full-screen app with its own page (`app/pages/tools/chart.vue`) and sidebar, not the shared tool page.
- Visitors can only choose the market and timeframe. Strategy settings are in `backend-chart-api/config.py`.
- Tests: `pip install -r requirements.txt` in a Python environment, then `docker compose up -d postgres` and `pytest` inside `backend-chart-api/`. Each test uses its own temporary schema, never your data.

### Deploy the API (Render)

1. Push the repo to GitHub.
2. On [Render](https://render.com): **New → Blueprint**, pick the repo. `render.yaml` creates the API.
3. Copy its URL into the site's Vercel project (Settings → Environment Variables) as `NUXT_PUBLIC_TOOLS_API`, then redeploy the site.
4. If the site isn't on `https://raksmey.tech`, change `ALLOWED_ORIGINS` on Render.

Every push to `main` that changes `backend-tool-api/` redeploys it. The free plan sleeps when idle (the first request then takes ~1 min) and has little CPU and disk: use a paid plan for long or 4K videos. Or run everything on one VPS: see "On a VPS" above.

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
│   ├── pages/                One file per URL: index (home), work/[slug], tools/index, tools/[slug], share/index, share/[slug]
│   ├── layouts/              Page frame (nav + footer)
│   ├── components/           Registered by file name, so the folder doesn't change how you use them
│   │   ├── layout/           Nav, footer, skip link, toasts
│   │   ├── sections/         Home page sections (Hero, About, Work, Tools, Contact)
│   │   ├── ui/               Small reusable pieces (tech cloud, timeline)
│   │   ├── work/             Project card + case study showcase
│   │   ├── admin/            Dashboard: login form and editors
│   │   ├── contact/          Contact form
│   │   ├── share/            Post row + post section for the Share pages
│   │   └── tools/            Parts all tools share (ToolCard, ToolIcon, FileDropZone…), then one folder per tool:
│   │       ├── remove-bg/    BackgroundRemover (main) + its parts
│   │       ├── subtitle/     SubtitleGenerator (main) + its parts
│   │       ├── chart/        ChartTool (main) + its parts
│   │       └── video/        VideoDownloader (main) + its parts
│   ├── composables/          Logic shared or kept out of components (useVideoDownload, useBackgroundRemoval…)
│   ├── data/                 Bundled defaults and tool code labels
│   │   └── tools/            Tools list (index.ts) + one text file per tool
│   ├── utils/                Small helpers, auto-imported (format, clipboard, download, url…)
│   ├── plugins/              GSAP, loaded only when a page needs it
│   └── assets/css/main.css   Colours, fonts, shared styles (buttons, inputs)
├── backend-laravel/          Laravel API: contact form, dashboard login and saving
├── public/                   Images and icons served as-is
├── backend-tool-api/         Python backend for the tools (see "Tools API" above)
├── backend-chart-api/        Python backend for the chart (see "Chart" above)
├── docs/                     This guide and the original plan (architecture.md stays local, not in git)
├── Dockerfile                Builds the website files and puts them in Caddy
├── .github/workflows/        Automatic checks and deploy (see "Automatic deploy" above)
├── server.sh                 One command to start, update or stop everything
├── docker-compose.yml        Runs all parts together
├── docker-compose.prod.yml   VPS only: domain and HTTPS
├── caddy/                    Web server: which address goes to which part
├── docker-compose.nginx.yml  VPS that already uses Nginx (with nginx/raksmey.tech.conf)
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
| Introduction, biography, email, socials, stats, portrait and CV | Admin → Profile |
| Experience and education | Admin → Experience or Education |
| Projects and case studies | Admin → Projects |
| Skills and technology logos | Admin → Skills or Technologies |
| Tool descriptions and static labels | Admin → Tools |
| Share page articles | Admin → Share posts |
| Navigation, branding, footer | Admin → Site settings |
| Section headings, buttons and form labels | Admin → Page text |
| Images and CV files | Admin → Media library |
| Colours and fonts | `app/assets/css/main.css`, fonts in `nuxt.config.ts` |
| Domain for sitemap / share links | `app/data/site.ts` (`url`) |
