#!/usr/bin/env sh
# Set up, test or run RetrofitIQ. Works in Git Bash, macOS and Linux.
#   scripts/dev.sh setup | test | e2e | run | record
set -eu
cd "$(dirname "$0")/.."

VENV=backend/.venv
if [ -x "$VENV/Scripts/python.exe" ]; then PY="$VENV/Scripts/python.exe"; else PY="$VENV/bin/python"; fi

case "${1:-}" in
  setup)
    if [ ! -d "$VENV" ]; then
      "$(command -v python3 || command -v python)" -m venv "$VENV"
      if [ -x "$VENV/Scripts/python.exe" ]; then PY="$VENV/Scripts/python.exe"; else PY="$VENV/bin/python"; fi
    fi
    "$PY" -m pip install -r backend/requirements.txt
    (cd frontend && npm ci)
    ;;
  test)
    "$PY" -m pytest -q backend/tests
    "$PY" -m pytest -q simulation-engine/tests
    (cd frontend && npm test && npm run build)
    ;;
  e2e)
    (cd frontend && npm run e2e)
    ;;
  run)
    # local settings such as the copilot key; .env is ignored by git
    if [ -f .env ]; then set -a; . ./.env; set +a; fi
    "$PY" -m uvicorn app.main:app --app-dir backend --port 8000 &
    backend=$!
    trap 'kill "$backend" 2>/dev/null || true' EXIT INT TERM
    (cd frontend && npm run dev)
    ;;
  record)
    "$PY" backend/tools/record_demo.py
    ;;
  *)
    echo "usage: scripts/dev.sh setup|test|e2e|run|record" >&2
    exit 2
    ;;
esac
