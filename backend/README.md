# Backend — RetrofitIQ

The FastAPI application: validates requests, runs the simulation engine and shapes one scenario result.

## Boundaries

- Keep route handlers thin; use Pydantic schemas and domain services.
- Import the deterministic engineering package from `simulation-engine/` rather than duplicating calculations.
- Use the same services for normal frontend requests and copilot tool calls.
- Return traceable structured results matching `contracts/simulate-response.schema.json`.
- Keep the core simulation independent of the LLM provider.

## Run, test and endpoints

See `../docs/end-to-end.md`.

## Layout

- `app/datasets.py`: networks the API can simulate; the geospatial loader plugs in here.
- `app/corridor.py`: the synthetic demo corridor.
- `app/optimiser.py`: calls the engine's adaptation optimiser for automatic upgrade selection.
- `app/simulate.py`: runs the engine and shapes the response.
- `app/context.py`, `app/report.py`, `app/sensitivity.py`: scenario setup, result sections and sensitivity runs.
- `app/copilot.py`: the allow-listed model tools.
- `tools/record_demo.py`: records the offline demo fallback.
