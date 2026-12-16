# RetrofitIQ

**Climate-Resilient Infrastructure Intelligence**  
An engineering-first proof of concept for exploring rainfall stress, infrastructure dependencies and adaptation options in one selected Bengaluru neighbourhood.

> **Product principle:** Engineering comes first. AI makes the engineering accessible and intelligent.

## What we are building

RetrofitIQ is one integrated web application: a shared map, scenario simulator, infrastructure-impact analysis, intervention comparison, reporting view and AI copilot. These are not separate products. They use the same area model, stable asset identifiers, scenario IDs and traceable simulation results.

The initial proof of concept is deliberately narrow:

1. Load one documented micro-area and its available road, drainage-context and facility data.
2. Configure a user-defined rainfall event.
3. Estimate catchment runoff and route volumes through a simplified, explicitly directed drainage graph.
4. Flag linked road assets as **modelled disruption proxies** using visible assumptions.
5. Recalculate road-network reachability to selected facilities.
6. Compare a baseline with one adaptation variant using the same rainfall event and topology.
7. Let an AI copilot explain structured backend results through approved tools.

This is a screening-level scenario model, **not** a calibrated flood forecast, flood-depth model, live warning system or certified municipal engineering tool.

## Scope priorities

| Priority | Scope | Rule |
|---|---|---|
| P0 — Must work | One area, map, rainfall/runoff, simplified drainage balance, road-impact proxy, accessibility, repeatable results | Complete this end-to-end before adding extras. |
| P1 — Strong differentiator | Intervention comparison, dependency visualisation, AI tool calling | Add only after P0 is stable. |
| P2 — Stretch | Report export, multiple hazards, advanced optimisation, production PostGIS deployment | Drop first if time or integration is at risk. |

## Repository layout

- `frontend/` — one React application and all user-facing workspaces.
- `backend/` — one modular FastAPI application and API orchestration.
- `simulation-engine/` — reusable Python engineering and geospatial package.
- `contracts/` — shared schemas and API contracts.
- `data/` and `simulation-engine/data/` — versioned data bundle and provenance.
- `docs/` — architecture, methods, decisions, data and team workflow.
- `visuals-and-pitch/` — presentation diagrams and pitch assets.

The folders are module boundaries, not separate user-facing applications. For the 24-hour prototype, keep one modular backend; do not introduce microservices.

## Shared development across three laptops

Three coding-agent environments work on bounded tasks on separate laptops:

| Agent | Proposed ownership | Branch after the foundation is merged |
|---|---|---|
| Claude Code | Frontend, FastAPI routes, app integration | `feature/api-ui` |
| DeepSeek Harness + DeepSeek V4.1 Flash | Deterministic simulation and tests | `feature/simulation-engine` |
| GLM-5.3 | Geospatial ingest, dataset validation and provenance | `feature/geospatial-data` |

These are provisional task assignments, not a ranking of model capability. Validate each agent with the short tasks in `docs/agent-workflow.md`. The human integration owner reviews and merges pull requests. Do not create parallel feature branches until the shared contracts and instructions are merged into `main`.

## Quickstart

Needs Python 3.11 or later and Node 24. From the repository root, in Git Bash, macOS or Linux:

```bash
scripts/dev.sh setup   # virtualenv and npm packages
scripts/dev.sh test    # backend, engine, frontend tests and build
scripts/dev.sh run     # http://localhost:5173
```

PowerShell without Git Bash: follow [`docs/end-to-end.md`](docs/end-to-end.md). Demo script and offline fallback: [`docs/DEMO.md`](docs/DEMO.md).

The optional copilot needs `ANTHROPIC_API_KEY` in the backend's environment (see `.env.example`). Everything else runs without it.

## What the prototype does

Six modules over one shared scenario result: dashboard, scenario simulator, dependency engine, copilot, adaptation and impact report. Corridor locations come from public maps (© OpenStreetMap contributors, ODbL; OpenCity drain layers) and engineering values are assumed. The model is not validated, and no output is a forecast or a certified design.

## Data honesty and provenance

Every asset and parameter must be classified as one of:

- `REAL_SOURCE_GEOMETRY`
- `ESTIMATED_ATTRIBUTE`
- `SYNTHETIC_ASSET`
- `USER_ASSUMPTION`
- `MODELLED_OUTPUT`

A published drain line does not by itself establish hydraulic direction, depth or capacity. A regional rainfall product is not a street-level observation. Unknown drainage capacities and road-impact thresholds must remain visible assumptions. Read `docs/data-sources.md` and `simulation-engine/data/DATA_PROVENANCE.md` before loading datasets.

## Engineering boundaries

- Use consistent SI units and validate inputs.
- Preserve source IDs and stable internal `asset_id` values.
- Use separate drainage and road graphs with explicit cross-system dependency links.
- Do not infer hydraulic direction solely from line vertex order or geometric crossings.
- Do not claim flood depth when the model only calculates an overflow proxy.
- Scenario runs are immutable and reproducible. Interventions create variants; they never mutate a baseline.
- AI tool calls must invoke the same deterministic backend services used by the UI. The AI must not invent or recalculate metrics.
- The core simulation must still work if the LLM provider is unavailable.

## Scaling to new wards and hazards

A new ward means ingesting its map and drain data, passing the provenance checks and registering a dataset; the API contracts stay the same. The ingest script is currently specific to this corridor, and the 3D view exists only for it. See [`docs/architecture.md`](docs/architecture.md) for the steps, how a new hazard plugs in, and which survey data would replace which assumptions.

## Current status

See [`STATUS.md`](STATUS.md).
