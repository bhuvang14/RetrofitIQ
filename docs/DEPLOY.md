# Deploying RetrofitIQ

## Quickest: one free Render service (recommended)

One web address serves both the site and the API, so there is no CORS or `VITE_API_BASE` to set.

1. Open <https://render.com/deploy?repo=https://github.com/bhuvang14/RetrofitIQ> and sign in with GitHub.
2. Accept the blueprint from `render.yaml`. Leave `ANTHROPIC_API_KEY` and `RETROFITIQ_DEMO_TOKEN` empty unless you want the copilot.
3. When the build finishes, the `https://...onrender.com` address Render shows is the public site.

A free instance sleeps when idle and takes about a minute to wake, so open the address shortly before showing it. The sections below describe the alternative: site and API on separate hosts.

**Status:** nothing has been deployed.

Checked on 17 December 2026 on one Windows laptop:

- A build with `VITE_API_BASE` pointing at a second port, served by `vite preview`, with the API run by `uvicorn` without reload, `RETROFITIQ_ALLOWED_ORIGINS` and `RETROFITIQ_DEMO_TOKEN` set and no `ANTHROPIC_API_KEY`. `frontend/tools/smoke-production.mjs` passed (dashboard, copilot panel, one city catchment run) with no console errors.
- `GET /health` answered; a CORS preflight was allowed for the listed origin and refused for another; the copilot answered 401 without or with a wrong code, 429 past the rate limit, and "unavailable" with no key.
- `vercel.json` parses as JSON.
- The one-service setup (`RETROFITIQ_SITE_DIR=frontend/dist`) passed the same smoke test from a single port.

Not tested: anything on Render, Vercel or Netlify, including whether they accept `render.yaml` and `vercel.json`; HTTPS; a cold start on a free instance; a real Anthropic key.

## 1. Backend (Render)

The API imports code and data from `simulation-engine/` and `geospatial/`, so deploy the whole repository, not only `backend/`.

1. In Render, choose **New > Blueprint** and select this repository. It reads `render.yaml`.
2. Or create a Python web service by hand:

| Setting | Value |
| --- | --- |
| Root directory | repository root |
| Build command | `pip install -r backend/requirements.txt` |
| Start command | `uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port $PORT` |
| Health check path | `/health` |
| Python | 3.12 (`PYTHON_VERSION=3.12.7`), the version CI tests |

3. Check `https://<api-host>/health` returns `{"status":"ok","model_version":"..."}`.

Railway and Fly.io can use the same build and start commands.

## 2. Frontend (Vercel)

The build reads files in `contracts/`, so the project root must be the repository root.

1. Import the repository in Vercel and leave the root directory as `./`. It reads `vercel.json`.
2. Add the environment variable `VITE_API_BASE=https://<api-host>` (no trailing slash). It is compiled into the site, so redeploy after changing it.
3. Deploy, and note the site's address.

On Netlify: base directory `frontend`, build command `npm run build`, publish directory `frontend/dist`, `NODE_VERSION=24`, and the same `VITE_API_BASE`.

## 3. Connect them

On the API host set `RETROFITIQ_ALLOWED_ORIGINS=https://<site-host>` (comma-separated if more than one, no trailing slash) and restart. Unset, only the local development addresses are allowed, so the browser blocks every call from the hosted site.

## Environment variables

| Variable | Where | Needed | Purpose |
| --- | --- | --- | --- |
| `VITE_API_BASE` | frontend build | yes | API address |
| `RETROFITIQ_ALLOWED_ORIGINS` | API | yes | Sites allowed to call the API |
| `RETROFITIQ_DEMO_TOKEN` | API | strongly advised in public | Required in the `X-Demo-Token` header for the copilot |
| `ANTHROPIC_API_KEY` | API | only for the copilot | Never put it in the frontend or the repository |
| `RETROFITIQ_COPILOT_MODEL` | API | no | Model override |
| `RETROFITIQ_COPILOT_RATE_PER_MINUTE` | API | no | Default 10 |
| `RETROFITIQ_COPILOT_MAX_TOKENS` | API | no | Default 4000 |

## When a variable is missing

The API starts either way; none of these stops it at startup.

| Missing | What you see |
| --- | --- |
| `VITE_API_BASE` | The site calls its own host and reports "Cannot reach the simulation backend" with the HTTP status |
| `RETROFITIQ_ALLOWED_ORIGINS` | The site reports "Cannot reach the simulation backend"; the browser console shows a CORS error |
| `ANTHROPIC_API_KEY` | The copilot panel says the key is not set; everything else works |
| `RETROFITIQ_DEMO_TOKEN` | No error: the copilot is open to anyone. `GET /api/copilot/status` shows `token_required: false` |

## Before sharing a public link

- The rate limit keys on the connecting address. Behind a host's proxy that is usually the proxy, so all visitors share one limit. With a real API key, set `RETROFITIQ_DEMO_TOKEN` and set a spending limit on the key.
- The simulation endpoints have no authentication or rate limit.
- Idle free instances may sleep, making the first request slow. Open `/health` a few minutes before a demo.

## Check a production build locally

From the repository root, with `scripts/dev.sh setup` done, use two terminals. Set the variables in the shell (PowerShell: `$env:NAME = "value"`).

```bash
# terminal 1 (on Windows: backend/.venv/Scripts/python)
RETROFITIQ_ALLOWED_ORIGINS=http://127.0.0.1:4173 backend/.venv/bin/python -m uvicorn app.main:app --app-dir backend --port 8000

# terminal 2
cd frontend
VITE_API_BASE=http://127.0.0.1:8000 npm run build
npm run preview -- --host 127.0.0.1
```

Open `http://127.0.0.1:4173`. In the browser's network panel, requests should go to port 8000 and succeed. Or, with both running and Microsoft Edge installed (`BROWSER_CHANNEL` picks another browser):

```bash
cd frontend
node tools/smoke-production.mjs
```

The build warns that one chunk exceeds 500 kB: the map drawing library, which loads only when a map is opened.

## City map

The city store and map tiles are in the repository, so there is nothing extra to build. The backend unpacks the store into `data/local-only/` on first use, so that folder must be writable. Set `RETROFITIQ_RUNS_DB` to keep stored city runs across redeploys. The tile file is read by byte range, so the frontend host must support range requests.
