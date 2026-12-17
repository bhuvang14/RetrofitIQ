#!/usr/bin/env sh
# Sets up (first run) and starts RetrofitIQ at http://localhost:8000. Needs Python and Node.js.
set -eu
cd "$(dirname "$0")"

PYTHON=$(command -v python3 || command -v python) || { echo "Python 3.11 or newer is not installed"; exit 1; }
command -v npm >/dev/null || { echo "Node.js is not installed"; exit 1; }

[ -x backend/.venv/bin/python ] || "$PYTHON" -m venv backend/.venv
echo "Installing Python packages..."
backend/.venv/bin/python -m pip install -q -r backend/requirements.txt
[ -d frontend/node_modules ] || npm ci --prefix frontend
echo "Building the website..."
npm run build --prefix frontend

if [ -f .env ]; then set -a; . ./.env; set +a; fi
echo "RetrofitIQ is starting at http://localhost:8000  (press Ctrl+C to stop)"
RETROFITIQ_SITE_DIR=frontend/dist exec backend/.venv/bin/python -m uvicorn app.main:app --app-dir backend --port 8000
