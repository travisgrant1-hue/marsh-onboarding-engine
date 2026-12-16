# Group Onboarding Engine API - production image
FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /srv

# Dependencies first (better layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application code and the web UI (copied into web/ by scripts/sync_web.sh)
COPY app ./app
COPY web ./web

# Non-root user; the only writable path is /srv/data (SQLite when no DATABASE_URL is set)
RUN useradd --system --uid 10001 --home /srv --shell /usr/sbin/nologin engine \
    && mkdir -p /srv/data && chown engine /srv/data
USER 10001

ENV APP_ENV=prod \
    SQLITE_PATH=/srv/data/onboarding.db

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health/live', timeout=4).status == 200 else 1)"

# --proxy-headers: Azure Container Apps terminates TLS in front of the app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]
