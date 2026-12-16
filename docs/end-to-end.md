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

None are required.

| Variable | Used by | Default | Purpose |
|---|---|---|---|
| `BACKEND_URL` | Vite dev server | `http://127.0.0.1:8000` | Where `/api` is proxied |
| `VITE_USE_MOCK` | frontend | unset | `true` shows a saved example, for UI work only |
| `PYTHON` | `npm run e2e` | `backend/.venv` interpreter | Python that runs the backend |
| `BROWSER_CHANNEL` | `npm run e2e` | `msedge` | Installed browser to drive, e.g. `chrome` |

## Tests

```powershell
backend/.venv/Scripts/python -m pytest backend/tests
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
| POST | `/api/simulate` | Run a rainfall scenario |

The other endpoints in `contracts/api.md` are not built.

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

| `area_id` | Source | Upgrades |
|---|---|---|
| `synthetic_corridor_01` | `backend/app/corridor.py` | 2, with invented costs |
| `engine_fixture_base` | `simulation-engine/tests/network_fixture.py` | none |
| `engine_fixture_blocked_outlet` | same | none |
| `engine_fixture_power_failure` | same | none |

## Known limitations

- **No heat.** The engine now has a heat model, but the API and frontend are not connected to it yet.
- **No geospatial loader.** No loader or interface for one exists. `backend/app/datasets.py` is where it would plug in.
- **No map.** The view is a schematic; there are no coordinates.
- **No real data.** Every dataset is synthetic.
- **Automatic upgrade selection** uses `simulation-engine/src/adaptation_sim.py`: least service loss, then lowest cost. It ignores blocked roads and overflow that cost no facility.
- An upgraded drain has unlimited capacity in the engine, so upgrades look optimistic and can move the overflow downstream.
- A drain can report overflow while its state is `normal`.
- Nothing is stored: there is no run history.
