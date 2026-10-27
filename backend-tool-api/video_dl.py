"""Video downloader: paste a link from TikTok, YouTube or Facebook and get the video file.

Uses yt-dlp (does the site-specific work) and ffmpeg (joins video + audio, makes MP3s).

POST /video/info      {"url": "..."}                    → title, thumbnail, duration and the qualities on offer
POST /video/prepare   {"url": "...", "quality": "720"}  → starts downloading here, returns {"job": "<token>"}
GET  /video/progress/<job>                              → status, percent, speed, time left; the file link when done
POST /video/cancel/<job>                                → stops a download
GET  /video/file/<job>                                  → the file itself, as a normal browser download

The site polls /progress to show a progress bar while this server downloads, then hands over a plain download
link: the visitor's browser never holds the whole video in memory (matters on phones).
Files are deleted FILE_TTL seconds after they finished preparing. Jobs live in memory, so run a single worker.

Errors come back as {"detail": "<code>"} (or "error": "<code>" in /progress); the site turns the code into a
friendly message.
"""

import copy
import os
import re
import secrets
import shutil
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

# No length or size limit by default (0 = none): even 10-hour videos work. Set these on the host to cap them.
MAX_DURATION = int(os.environ.get("MAX_DURATION_MIN", "0")) * 60
MAX_FILESIZE = int(os.environ.get("MAX_FILESIZE_MB", "0")) * 1024 * 1024
# What stops a huge video (10 h of 4K ≈ 100 GB) filling the disk: downloads stop below this much free space
MIN_FREE_DISK = int(os.environ.get("MIN_FREE_DISK_MB", "1024")) * 1024 * 1024
FILE_TTL = 15 * 60
MAX_JOBS = 2  # downloads running at the same time; others wait up to JOB_WAIT seconds
JOB_WAIT = 30 * 60  # long enough for a batch of links to queue behind two slow downloads
QUALITIES = [2160, 1440, 1080, 720, 480, 360]
INFO_TTL = 10 * 60  # /info results are reused by /prepare, so the download starts without a second lookup
PARALLEL_PIECES = 16  # sites limit speed per connection: download pieces of the file at the same time
FILES_DIR = Path(tempfile.gettempdir()) / "video-dl"
COOKIES_FILE = os.environ.get("COOKIES_FILE", str(Path(__file__).parent / "secrets" / "cookies.txt"))
TOKEN_RE = re.compile(r"[A-Za-z0-9_-]{22}")

# Only links from these sites are accepted. Keeps the API from being used to fetch any address
# (including private ones inside the host's network). Subdomains count: m.facebook.com, vm.tiktok.com…
SITES = {
    "youtube.com": "YouTube",
    "youtu.be": "YouTube",
    "tiktok.com": "TikTok",
    "facebook.com": "Facebook",
    "fb.watch": "Facebook",
}


router = APIRouter(prefix="/video")
slots = threading.BoundedSemaphore(MAX_JOBS)


class InfoRequest(BaseModel):
    url: str


class PrepareRequest(BaseModel):
    url: str
    quality: str  # "1080", "720", "480", "360", "best" or "audio"


@dataclass
class Job:
    url: str
    quality: str
    status: str = "waiting"  # waiting → downloading → processing → done, or error
    # YouTube sends video and audio as separate parts. Each part gets a share of the bar (weights),
    # filled by how many of its pieces are done: byte totals are only guesses until the end.
    weights: list = field(default_factory=lambda: [1.0])
    sizes: list = field(default_factory=lambda: [0])  # known part sizes, 0 = unknown
    part: int = 0
    part_fraction: float = 0
    part_total: int = 0
    done_bytes: int = 0
    current_bytes: int = 0
    speed: float = 0
    eta: int = 0
    name: str = ""
    size: int = 0
    error: str = ""
    cancelled: bool = False
    created: float = field(default_factory=time.time)
    finished: float = 0  # when it became done / error: the file is kept FILE_TTL from here


jobs: dict = {}
info_cache: dict = {}  # url → (time, yt-dlp info)


class Cancelled(Exception):
    pass


def site_of(url: str) -> str:
    """Name of the site the link is from, or a 400 if it's not a link we accept."""
    parts = urlparse(url.strip())
    host = (parts.hostname or "").lower()
    if parts.scheme in ("http", "https"):
        for domain, name in SITES.items():
            if host == domain or host.endswith("." + domain):
                return name
    raise HTTPException(400, "unsupported")


def error_code(err: DownloadError) -> str:
    message = str(err).lower()
    if "not a bot" in message or "rate-limit" in message or "429" in message:
        return "blocked"
    if "private" in message or "login" in message or "log in" in message or "sign in" in message:
        return "private"
    if "unavailable" in message or "not found" in message or "404" in message or "removed" in message:
        return "not_found"
    return "failed"


def ydl_options(**extra) -> dict:
    options = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "noplaylist": True,
        "allowed_extractors": ["default", "-generic"],
        "socket_timeout": 20,
        "max_filesize": MAX_FILESIZE or None,
        "concurrent_fragment_downloads": PARALLEL_PIECES,
        # Splits YouTube files into pieces so they download in parallel (still reports progress, unlike aria2c)
        "extractor_args": {"youtube": {"formats": ["dashy"]}},
    }
    # Optional: a cookies.txt from a logged-in browser gets past YouTube's "confirm you're not a bot".
    # Drop it in backend-tool-api/secrets/ (never in git or the image), or point COOKIES_FILE elsewhere.
    if os.path.isfile(COOKIES_FILE):
        options["cookiefile"] = COOKIES_FILE
    options.update(extra)
    return options


def fetch_info(ydl: YoutubeDL, url: str) -> dict:
    """Looks the video up and chooses formats with this ydl's settings.

    The site's raw answer (before any format is chosen) is cached, so /prepare after /info skips the lookup
    and still picks the right format for its quality.
    """
    url = url.strip()
    cached = info_cache.get(url)
    try:
        if cached and cached[0] > time.time() - INFO_TTL:
            raw = cached[1]
        else:
            raw = ydl.extract_info(url, download=False, process=False)
            # YouTube's piece lists are lazy (can't be copied): turn them into plain lists first
            for f in raw.get("formats") or []:
                if f.get("fragments") is not None and not isinstance(f["fragments"], list):
                    f["fragments"] = list(f["fragments"])
            try:
                info_cache[url] = (time.time(), copy.deepcopy(raw))
            except Exception:
                pass  # data that still can't be copied just gets looked up again
        # Copy: yt-dlp changes the dict while choosing formats
        data = ydl.process_ie_result(copy.deepcopy(raw), download=False)
    except DownloadError as err:
        raise HTTPException(422, error_code(err)) from err
    if not data or data.get("_type") == "playlist" or "entries" in data:
        raise HTTPException(422, "not_single")
    if data.get("is_live"):
        raise HTTPException(422, "live")
    if MAX_DURATION and (data.get("duration") or 0) > MAX_DURATION:
        raise HTTPException(413, "too_long")
    return data


def native_quality(data: dict) -> int | None:
    """Highest tier in QUALITIES this video genuinely has a format for, or None if no sized
    video format was found at all. Uses the short side, so 1080×1920 phone videos count as 1080p."""
    sides = [
        min(f["width"], f["height"])
        for f in data.get("formats") or []
        if f.get("vcodec") != "none" and f.get("width") and f.get("height")
    ]
    # 0.9: sizes like 1024×576 still count as 480p, not just exact matches
    return next((q for q in QUALITIES if any(side >= q * 0.9 for side in sides)), None)


def quality_info(data: dict) -> dict:
    """Qualities worth offering, plus the highest one the video actually has. Once any sized
    video format is found, the full ladder is offered: picking above the native tier downloads
    the video's real best format and then upscales it with ffmpeg (see run_job), so a visitor
    can always get the size they asked for — it just won't look sharper than the source."""
    native = native_quality(data)
    if native is None:
        return {"list": ["best", "audio"], "native": None}
    return {"list": [str(q) for q in QUALITIES] + ["audio"], "native": str(native)}


def format_options(quality: str) -> dict:
    if quality == "audio":
        return {
            "format": "ba/b",
            "postprocessors": [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}
            ],
            # LAME's fastest mode: same 192 kbps, about twice as fast to make
            "postprocessor_args": {"extractaudio": ["-compression_level", "9"]},
        }
    # H.264 + AAC in MP4 plays everywhere, including older iPhones. Above 1080p YouTube has no H.264,
    # so prefer VP9 there: it plays in far more places than AV1.
    codec = "vcodec:vp9" if quality.isdigit() and int(quality) > 1080 else "vcodec:h264"
    sort = [codec, "acodec:aac", "ext:mp4:m4a"]
    if quality != "best":
        sort.insert(0, f"res:{quality}")
    return {"format": "bv*+ba/b", "format_sort": sort, "merge_output_format": "mp4"}


def safe_name(title: str) -> str:
    name = re.sub(r'[\\/:*?"<>|\r\n\t]+', " ", title)
    return re.sub(r"\s+", " ", name).strip(" .")[:80] or "video"


def sweep() -> None:
    """Deletes files and jobs that finished more than FILE_TTL ago. Running downloads are never touched."""
    for url, (created, _) in list(info_cache.items()):
        if created < time.time() - INFO_TTL:
            info_cache.pop(url, None)
    cutoff = time.time() - FILE_TTL
    for token, job in list(jobs.items()):
        if job.finished and job.finished < cutoff:
            jobs.pop(token, None)
    if FILES_DIR.is_dir():
        for folder in FILES_DIR.iterdir():
            if folder.stat().st_mtime < cutoff and folder.name not in jobs:
                shutil.rmtree(folder, ignore_errors=True)


def on_progress(job: Job, d: dict) -> None:
    if job.cancelled:
        raise Cancelled()
    if d["status"] == "downloading":
        job.current_bytes = d.get("downloaded_bytes") or 0
        # The size YouTube lists up front is exact; yt-dlp's own guess early on can be 2× too big
        known = job.sizes[job.part] if job.part < len(job.sizes) else 0
        job.part_total = known or d.get("total_bytes") or d.get("total_bytes_estimate") or 0
        # Bytes move smoothly; finished pieces only count once a whole (often ~10 MB) piece is done
        by_bytes = job.current_bytes / job.part_total if job.part_total else 0
        by_pieces = (d.get("fragment_index") or 0) / d["fragment_count"] if d.get("fragment_count") else 0
        job.part_fraction = min(1.0, max(by_bytes, by_pieces))
        if MAX_FILESIZE and d.get("total_bytes") and job.done_bytes + d["total_bytes"] > MAX_FILESIZE:
            raise HTTPException(413, "too_big")
        check_disk()
        job.speed = d.get("speed") or 0
        # Time left for the whole file (all parts), not just the part downloading now
        remaining = job.part_total - job.current_bytes + sum(job.sizes[job.part + 1 :])
        job.eta = round(remaining / job.speed) if job.speed and remaining > 0 else round(d.get("eta") or 0)
    elif d["status"] == "finished":
        job.done_bytes += d.get("total_bytes") or d.get("downloaded_bytes") or job.current_bytes
        job.current_bytes = job.part_total = 0
        job.part_fraction = 0
        job.part += 1


def part_weights(parts: list, duration: float) -> tuple:
    """Share of the bar for each part, by size. Unknown sizes: video counts as most of it, audio a little."""
    sizes = [
        int(p.get("filesize") or p.get("filesize_approx") or (p.get("tbr") or 0) * duration * 125)
        for p in parts
    ]
    guess = [s if all(sizes) else (85 if p.get("vcodec") != "none" else 15) for s, p in zip(sizes, parts)]
    return [g / sum(guess) for g in guess] if sum(guess) else [1 / len(parts)] * len(parts), sizes


def percent(job: Job) -> int:
    if job.status == "done":
        return 100
    w = job.weights
    filled = sum(w[: job.part]) + (w[job.part] * job.part_fraction if job.part < len(w) else 0)
    return min(99, int(filled * 100))


def on_postprocess(job: Job, d: dict) -> None:
    # Joining video + audio or making the MP3: no byte progress, so the site shows "Finishing up…"
    if d["status"] == "started" and d.get("postprocessor") != "MoveFiles":
        job.status = "processing"


def check_disk(needed: int = 0) -> None:
    FILES_DIR.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(FILES_DIR).free - needed < MIN_FREE_DISK:
        raise HTTPException(507, "no_space")


def upscale(path: Path, height: int, job: Job) -> None:
    """Re-encodes path to `height` pixels tall with ffmpeg. This doesn't add real detail, it just
    matches the file to the size a visitor picked when the video's own source is smaller than that."""
    tmp = path.with_name(f"{path.stem}.up{path.suffix}")
    proc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-i", str(path),
            "-vf", f"scale=-2:{height}:flags=lanczos",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "copy",
            str(tmp),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    while proc.poll() is None:
        if job.cancelled:
            proc.terminate()
            raise Cancelled()
        time.sleep(0.3)
    if proc.returncode != 0 or not tmp.is_file():
        tmp.unlink(missing_ok=True)
        raise HTTPException(422, "failed")
    tmp.replace(path)


def run_job(token: str, job: Job) -> None:
    folder = FILES_DIR / token
    try:
        if not slots.acquire(timeout=JOB_WAIT):
            raise HTTPException(503, "busy")
        try:
            if job.cancelled:
                raise Cancelled()
            folder.mkdir(parents=True)
            job.status = "downloading"
            options = ydl_options(
                outtmpl=str(folder / "download.%(ext)s"),
                progress_hooks=[lambda d: on_progress(job, d)],
                postprocessor_hooks=[lambda d: on_postprocess(job, d)],
                **format_options(job.quality),
            )
            with YoutubeDL(options) as ydl:
                data = fetch_info(ydl, job.url)
                # Formats are already chosen: split the bar between them before anything downloads
                job.weights, job.sizes = part_weights(data.get("requested_formats") or [data], data.get("duration") or 0)
                # Stop now, not hours in, when the expected file clearly won't fit on the disk
                check_disk(sum(job.sizes))
                try:
                    ydl.process_ie_result(data, download=True)
                except DownloadError as err:
                    raise HTTPException(422, error_code(err)) from err

            # No finished file means the download stopped (e.g. it went over MAX_FILESIZE)
            done = [f for f in folder.iterdir() if f.suffix != ".part"]
            if not done:
                raise HTTPException(413, "too_big")
            file = max(done, key=lambda f: f.stat().st_size)
            final = folder / f"{safe_name(data.get('title') or 'video')}{file.suffix}"
            file.rename(final)

            # The video genuinely only has formats up to `native`: stretch the real download to
            # the size the visitor picked, rather than silently handing back a smaller file.
            native = native_quality(data)
            if job.quality.isdigit() and native is not None and int(job.quality) > native:
                job.status = "processing"
                check_disk()
                upscale(final, int(job.quality), job)

            job.name, job.size = final.name, final.stat().st_size
            job.status = "done"
            job.finished = time.time()
        finally:
            slots.release()
    except Exception as err:
        shutil.rmtree(folder, ignore_errors=True)
        if job.cancelled:
            job.error = "cancelled"
        elif isinstance(err, HTTPException):
            job.error = err.detail
        else:
            job.error = "failed"
        job.status = "error"
        job.finished = time.time()


def find_job(token: str) -> Job:
    job = jobs.get(token) if TOKEN_RE.fullmatch(token) else None
    if not job:
        raise HTTPException(404, "expired")
    return job


@router.post("/info")
def info(body: InfoRequest) -> dict:
    platform = site_of(body.url)
    sweep()
    with YoutubeDL(ydl_options()) as ydl:
        data = fetch_info(ydl, body.url)
    quality = quality_info(data)
    return {
        "title": data.get("title") or "Video",
        "uploader": data.get("uploader") or data.get("channel") or "",
        "thumbnail": data.get("thumbnail") or "",
        "duration": round(data.get("duration") or 0),
        "platform": platform,
        "qualities": quality["list"],
        "nativeMax": quality["native"],
    }


@router.post("/prepare")
def prepare(body: PrepareRequest) -> dict:
    site_of(body.url)
    if body.quality not in [str(q) for q in QUALITIES] + ["best", "audio"]:
        raise HTTPException(400, "bad_quality")
    sweep()
    token = secrets.token_urlsafe(16)
    jobs[token] = Job(url=body.url, quality=body.quality)
    threading.Thread(target=run_job, args=(token, jobs[token]), daemon=True).start()
    return {"job": token}


@router.get("/progress/{token}")
def progress(token: str) -> dict:
    job = find_job(token)
    downloaded = job.done_bytes + job.current_bytes
    # Shown as "20 MB / 38 MB": finished parts + this part's guess + the known size of parts still to come
    total = job.done_bytes + job.part_total + sum(job.sizes[job.part + 1 :]) if job.part_total else 0
    return {
        "status": job.status,
        "percent": percent(job),
        "downloaded": downloaded,
        "total": max(total, downloaded) if total else 0,
        "speed": round(job.speed),
        "eta": job.eta,
        "error": job.error,
        "file": f"/video/file/{token}" if job.status == "done" else "",
        "name": job.name,
        "size": job.size,
    }


@router.post("/cancel/{token}")
def cancel(token: str) -> dict:
    find_job(token).cancelled = True
    return {"ok": True}


@router.get("/file/{token}")
def file(token: str) -> FileResponse:
    folder = FILES_DIR / token
    files = list(folder.iterdir()) if TOKEN_RE.fullmatch(token) and folder.is_dir() else []
    if not files:
        raise HTTPException(404, "expired")
    # Not deleted after sending: some phone browsers request the file twice. sweep() removes it later.
    return FileResponse(files[0], filename=files[0].name)

