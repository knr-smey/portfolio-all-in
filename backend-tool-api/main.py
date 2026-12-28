"""Backend for the site's free tools: one FastAPI app, one server.

  /remove-bg   Background remover (remove_bg.py)
  /video/...   Video downloader   (video_dl.py)

Run with `npm run api` (Docker). Jobs live in memory, so run a single worker.
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import remove_bg
import video_dl

app = FastAPI(title="Tools API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get(
        "ALLOWED_ORIGINS", "https://raksmey.tech,http://localhost:3000"
    ).split(","),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.include_router(remove_bg.router)
app.include_router(video_dl.router)


@app.get("/")
def health() -> dict:
    return {"ok": True}
