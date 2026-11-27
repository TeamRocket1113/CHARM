#!/usr/bin/env bash
# Runs DB migrations, then boots the API. Used as the container CMD.
set -euo pipefail

echo "[start.sh] Running Alembic migrations..."
alembic upgrade head

echo "[start.sh] Starting Uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
