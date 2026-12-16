# Backend — RetrofitIQ

This directory will contain the single modular FastAPI application. It validates requests, assigns scenario/run IDs, orchestrates geospatial and simulation services, serves GeoJSON/results, and exposes the approved AI copilot tools.

## Boundaries

- Keep route handlers thin; use Pydantic schemas and domain services.
- Import the deterministic engineering package from `simulation-engine/` rather than duplicating calculations.
- Use the same services for normal frontend requests and copilot tool calls.
- Return traceable structured results matching `contracts/simulation-result.schema.json`.
- Keep the core simulation independent of the LLM provider.

## Run

From the repository root (PowerShell):

```powershell
python -m venv backend/.venv
backend/.venv/Scripts/python -m pip install -r backend/requirements.txt
backend/.venv/Scripts/python -m uvicorn app.main:app --app-dir backend --port 8000
backend/.venv/Scripts/python -m pytest backend/tests
```

## What exists

`GET /health` and `POST /api/simulate` (see `../contracts/simulate.md`). The other endpoints in `../contracts/api.md` are not built.

- `app/corridor.py`: synthetic demo network, to be replaced by the geospatial dataset.
- `app/optimiser.py`: placeholder upgrade search. Replace `select_upgrades` with the adaptation optimiser.
- `app/simulate.py`: runs the engine and shapes the response.
