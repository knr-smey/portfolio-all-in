# Chart API, its price worker and the Telegram bot: one image, three commands (see docker-compose.yml).
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=/data \
    PORT=8000

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --retries 5 --timeout 60 -r requirements.txt
COPY *.py ./

# Runs without admin rights; /data is the volume with prices
RUN useradd -r -s /usr/sbin/nologin appuser && mkdir -p /data && chown appuser /data
USER appuser

CMD ["gunicorn", "-c", "gunicorn.conf.py", "app:app"]
