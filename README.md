# Rak Smey Portfolio

The personal portfolio of Rak Smey, a designer and creative developer in Phnom Penh, Cambodia. It shows selected projects and offers free tools that anyone can use and share.

## What's inside

- **Projects**: each one has its own case study page.
- **Free tools**
  - **Background remover**: turns a photo into a transparent PNG.
  - **Video downloader**: saves videos or audio from TikTok, YouTube and Facebook.
  - **Subtitle generator** (preview): the editor for timed subtitles in Khmer and other languages. It shows sample captions for now.
  - **Chart**: live Bitcoin and gold charts with signals and a backtest. For learning only.
  - **Trade Learn**: trading lessons with quizzes, a position size calculator, and a strategy test with fake money. See the [Trade Learn guide](docs/trade-learn.md).
- **Share**: roadmaps, tips and news.
- **Dashboard**: a private page to edit experience and education.
- Works on phones, with dark and light themes.

## Technology

| Part | Made with |
| --- | --- |
| Website | Vue 3, Nuxt 4 (static build), TypeScript, GSAP, plain CSS |
| Site API (contact form, dashboard) | Laravel 13, PHP 8.4 |
| Tools API | Python, FastAPI, ONNX Runtime (AI background removal), yt-dlp, FFmpeg |
| Chart API | Python, FastAPI, pandas, Lightweight Charts |
| Database | PostgreSQL 17 |
| Email | Resend |
| Server | Docker Compose, Caddy, optional Nginx in front |
| Tests and deploy | GitHub Actions |

## How it fits together

```mermaid
flowchart TB
    visitor["Visitor"] --> caddy["Caddy<br/>Vue pages"]
    caddy -- "/api" --> laravel["Laravel<br/>contact form, dashboard"]
    caddy -- "/api/chart" --> chart["FastAPI<br/>chart"]
    caddy -- "api subdomain" --> tools["FastAPI<br/>background remover, video downloader"]
    laravel --> db[("PostgreSQL")]
    chart --> db
```

## Run it

You need Docker.

```bash
./server.sh start
```

Then open http://localhost:3000.

| Folder | What's in it |
| --- | --- |
| `app/` | Website (Vue) |
| `backend-laravel/` | Site API |
| `backend-tool-api/` | Tools API |
| `backend-chart-api/` | Chart API, live prices, Telegram alerts, Trade Learn's paper-trading bot (`learn/`) |
| `caddy/`, `nginx/` | Web server settings |

Deploying to a server, HTTPS, tests and settings are in the [setup guide](docs/setup.md).
