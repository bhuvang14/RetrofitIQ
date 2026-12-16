# Simulation Engine — RetrofitIQ

This is the deterministic Python engineering package consumed by the FastAPI backend. It is not a separate user-facing application or independently deployed microservice.

## Proposed package boundaries

- `src/retrofit_iq/simulation/` — rainfall/runoff, simplified drainage balance, scenario execution and result assembly.
- `src/retrofit_iq/geospatial/` — geometry validation, CRS handling, clipping, stable feature IDs and network-topology diagnostics.
- `tests/simulation/` and `tests/geospatial/` — deterministic unit and integration tests.
- `data/` — small permitted fixtures and provenance manifest; large or restricted local-only datasets stay out of Git.

## Rules

- Use SI units consistently and validate finite numeric inputs.
- Preserve source IDs and stable asset IDs.
- A published line is not automatically a hydraulic edge; direction, connectivity and capacity require evidence or explicit assumptions.
- Keep drainage and road graphs separate; use explicit cross-system dependency records.
- Expose overflow as a modelled proxy. Do not fabricate flood depths.
- Make runs repeatable and immutable; interventions produce variants.

See `../docs/engineering-methodology.md` and `../contracts/` before implementing functions.
