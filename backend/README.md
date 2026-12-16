# Backend — RetrofitIQ

This directory will contain the single modular FastAPI application. It validates requests, assigns scenario/run IDs, orchestrates geospatial and simulation services, serves GeoJSON/results, and exposes the approved AI copilot tools.

## Boundaries

- Keep route handlers thin; use Pydantic schemas and domain services.
- Import the deterministic engineering package from `simulation-engine/` rather than duplicating calculations.
- Use the same services for normal frontend requests and copilot tool calls.
- Return traceable structured results matching `contracts/simulation-result.schema.json`.
- Keep the core simulation independent of the LLM provider.

The backend implementation and tested launch command have not yet been added. Do not claim this folder is runnable until they exist and tests pass.
