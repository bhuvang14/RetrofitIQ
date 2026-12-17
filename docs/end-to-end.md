# Running RetrofitIQ end to end

Flow: React form → `POST /api/simulate` → FastAPI → `simulation-engine` → JSON result → React views.

## Start the backend

From the repository root:

```powershell
python -m venv backend/.venv
backend/.venv/Scripts/python -m pip install -r backend/requirements.txt
backend/.venv/Scripts/python -m uvicorn app.main:app --app-dir backend --port 8000
```

On macOS or Linux use `backend/.venv/bin/python`. Restart the server after code changes.

## Start the frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Environment variables

None are required. `scripts/dev.sh run` reads them from a `.env` file at the repository root if there is one.

| Variable | Used by | Default | Purpose |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | backend | unset | Enables the copilot |
| `ANTHROPIC_BASE_URL` | backend | Anthropic | Another Anthropic-compatible provider, such as DeepSeek (not yet tried with a working key) |
| `RETROFITIQ_COPILOT_MODEL` | backend | `claude-opus-5-5` | Copilot model |
| `BACKEND_URL` | Vite dev server | `http://127.0.0.1:8000` | Where `/api` is proxied |
| `VITE_USE_MOCK` | frontend | unset | `true` shows a saved example, for UI work only |
| `PYTHON` | `npm run e2e` | `backend/.venv` interpreter | Python that runs the backend |
| `BROWSER_CHANNEL` | `npm run e2e` | `msedge` | Installed browser to drive, e.g. `chrome` |

Deployment variables: `DEPLOY.md`.

## Tests

```powershell
backend/.venv/Scripts/python -m pytest backend/tests
backend/.venv/Scripts/python -m pytest simulation-engine/tests
cd frontend
npm test
npm run build
npm run e2e
```

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness and model version |
| GET | `/api/v1/areas` | Datasets and their upgrade options |
| POST | `/api/simulate` | Run a scenario |
| POST | `/api/sensitivity` | How much the recommendation depends on assumptions |
| GET | `/api/copilot/status` | Whether the copilot is configured |
| POST | `/api/copilot` | Ask about a scenario; see `contracts/copilot-response.schema.json` |

The city-map and area endpoints are listed in `contracts/api.md`.

## Example

Request:

```json
{
  "area_id": "synthetic_corridor_01",
  "rainfall": { "rain_depth_mm": 60, "duration_hours": 1, "source_class": "USER_ASSUMPTION" },
  "budget_inr": 3000000,
  "upgrade_ids": ["upgrade_D2"]
}
```

`upgrade_ids` is optional. Response, shortened (a full one is in `contracts/simulate-mock-response.json`):

```json
{
  "status": "COMPLETED",
  "intervention": { "spent_inr": 2500000, "selection_method": "USER_SELECTED" },
  "comparison": [
    { "key": "service_loss", "unit": "priority points", "baseline": 16.0, "after": 10.0, "delta": -6.0 }
  ]
}
```

## Datasets

The interface lists `koramangala_80ft_real`, plus areas opened from the City map (`area_<drain id>`). The others are unlisted test fixtures.

| `area_id` | Source | Upgrades |
|---|---|---|
| `koramangala_80ft_synthetic` (tests only) | `geospatial/` | 10, illustrative costs |
| `koramangala_80ft_real` | `geospatial/koramangala_80ft_real.json`, built by `geospatial/build_corridor.py` | 9 (6 grey, 3 nature-based), screening costs. Mapped locations; hydraulics, power links and costs assumed. Map data © OpenStreetMap contributors (ODbL); drains from OpenCity |
| `synthetic_corridor_01` | `backend/app/corridor.py` | 2, invented costs |
| `engine_fixture_base` | `simulation-engine/tests/network_fixture.py` | none |
| `engine_fixture_blocked_outlet` | same | none |
| `engine_fixture_power_failure` | same | none |

## Known limitations

- **Mapped locations only.** Capacities, flow direction, power links, wind exposure and costs are assumed. The map joins points with straight lines.
- **Not validated.** No comparison with observed flooding. Road blocking is a proxy rule, not depth or extent.
- **Automatic upgrade selection** minimises service loss, then cost. It ignores blocked roads and overflow that cost no facility.
- An upgraded drain has unlimited capacity, so upgrades look optimistic and can raise overflow downstream.
- A drain can report overflow while its state is `normal`.
- Fallen trees are not cleared by any upgrade, so in some storms no affordable upgrade helps.
- The copilot endpoint has a rate limit and an optional shared demo token, which is not user authentication. Set the token before exposing a backend with a key.
- Only city catchment runs are stored; corridor and area runs are not.
