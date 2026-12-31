# Chart API, its price worker and the Telegram bot: one image, three commands (see docker-compose.yml).
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --retries 5 --timeout 60 -r requirements.txt
COPY *.py ./
COPY learn/ ./learn/

# Runs without admin rights
RUN useradd -r -s /usr/sbin/nologin appuser
USER appuser

# No access log: visitors can ask for the live price every 2 seconds.
# Open price streams never end by themselves: on a restart, close them after 3 seconds.
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2", "--no-access-log", "--timeout-graceful-shutdown", "3"]
