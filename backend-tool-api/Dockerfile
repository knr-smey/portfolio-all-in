# Tools API. Runs the same locally (docker compose) and on Render.
# The video downloader needs ffmpeg (join video + audio, make MP3s) and Deno (yt-dlp uses it to read
# YouTube's player code), so this runs as a container rather than on Vercel.
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
COPY --from=denoland/deno:bin-2.4.5 /deno /usr/local/bin/deno

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --retries 5 --timeout 60 -r requirements.txt
COPY *.py .

ENV PORT=8000
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port $PORT"]
