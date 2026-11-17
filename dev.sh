#!/usr/bin/env bash
# Starts backend (8000) and frontend (5174). Ctrl+C stops both.
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
trap 'kill 0' EXIT

(cd "$ROOT/Job-Search-BE" && .venv/bin/uvicorn app.main:app --reload --port 8000) &
(cd "$ROOT/Job-Search-FE" && npm run dev) &
wait
