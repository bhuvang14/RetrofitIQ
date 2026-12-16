# Architecture — RetrofitIQ

## Architecture decision

Build one integrated React application and one modular FastAPI backend. Keep geospatial processing, deterministic simulation, road-impact analysis, intervention logic and AI orchestration as separate modules/packages, but do not split them into microservices for the hackathon.

For the initial demo, prefer a versioned local GeoJSON/JSON dataset bundle and JSON or SQLite scenario persistence. Add PostgreSQL/PostGIS only if the team can initialise and verify it early without putting the P0 workflow at risk. A local demo must not depend on internet access except for optional basemap/LLM access.

## Logical architecture

```mermaid
flowchart TD
  U[Urban planner / judge] --> UI[Single React + TypeScript application]
  UI --> API[FastAPI API and orchestration]
  API --> GEO[Geospatial preparation/service]
  API --> ENG[Deterministic engineering domain]
  API --> COP[AI tool orchestrator]
  ENG --> RUN[Shared scenario and result objects]
  GEO --> DATA[Versioned GeoJSON / JSON dataset bundle]
  DATA --> RUN
  RUN --> STORE[JSON / SQLite run store]
  COP --> ENG
  RUN --> UI
```

## Shared source of truth

Every screen and tool must use the same:
- `area_id` and dataset version;
- stable `asset_id` and source ID;
- scenario configuration and `scenario_id`;
- immutable `run_id` and model version;
- units, provenance classes, assumptions and warnings.

The map does not calculate risk. The frontend renders returned values. The copilot does not recalculate values. It calls the same domain services as the normal UI and explains the structured response.

## Module boundaries

| Module | Owns | Must not own |
|---|---|---|
| Frontend | Forms, map layers, result rendering, copilot conversation | Hydrology equations or invented metrics |
| API layer | Pydantic validation, IDs, orchestration, serialisation, errors | Domain equations embedded in route handlers |
| Geospatial service | CRS checks, geometry validation, clipping, stable feature IDs | Inferring hydraulic connectivity from line crossings or vertex order |
| Runoff service | Unit-safe rainfall/runoff calculations | Road disruption decisions |
| Drainage service | Directed graph routing and simplified storage/capacity balance | Claims of calibrated hydraulic performance |
| Impact service | Explicit cross-system links, road flags, accessibility metrics | Invented flood depths or emergency response time |
| Intervention service | Controlled scenario variants and comparisons | Mutating baseline assets/runs |
| Copilot service | Approved tool selection, schema validation, result-grounded explanations | Arbitrary Python/SQL/shell execution or unapproved network calls |

## Runtime architecture

The product has one website and one shared backend. Dashboard, map, simulator, dependency analysis, intervention planner, copilot and reports are navigable workspaces within that application. They are not separate deployables.

At runtime, configure one LLM provider for the copilot. Claude Code, DeepSeek Harness and GLM-5.3 are development agents and are not automatically three runtime models.

## Reliability fallback

- Keep a pinned local dataset bundle and seeded demo scenario.
- If basemap tiles fail, show the study-area geometry over a local neutral background.
- If the LLM fails, the normal UI must still run simulations and compare interventions.
- If persistence is unavailable, use a local JSON/SQLite fallback appropriate to the demo.
