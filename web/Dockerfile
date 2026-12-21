# The BeyondLedger site only: FastAPI, uvicorn and Markdown, not the episodes' harness dependencies.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/* \
    && pip install fastapi==0.165.2 uvicorn==0.55.0 markdown==3.11.4
COPY web ./web
EXPOSE 8096
HEALTHCHECK --interval=10s --timeout=5s --retries=6 CMD curl -fsS http://localhost:8096/api/health || exit 1
CMD ["python", "-m", "web"]
