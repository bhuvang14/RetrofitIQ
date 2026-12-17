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

## Optimiser scaling limit

The exact optimiser evaluates all `2^n` subsets of `n` candidate upgrades. At about 0.3 ms per plan on the demo corridor, 12 upgrades (4,096 plans) take about 1.4 s, and one request searches several variants (cost levels, effect levels, weighting). Above `MAX_EXACT_UPGRADES` (12, `simulation-engine/src/config.py`) the engine uses a greedy search: add whatever avoids the most service loss per rupee, try pairs when no single upgrade helps, drop upgrades that do not matter, and compare with the best single upgrade.

The greedy plan is not guaranteed optimal; `intervention.optimiser_method` and the strategy label say which search ran. A larger catalogue would also need the per-upgrade ranking and variant searches to be cached or run as a background job. An integer-programming solver is not a direct substitute, because service loss comes from the cascade and is not a linear function of the chosen upgrades.

## City store

`geospatial/build_city.py` turns the map extracts into one SQLite file. A request reads only its own scope from it:

```
city.sqlite -> city_store.extract (one catchment, or what drains into a reach)
            -> loader.validate -> hazard_model / cascade_engine -> backend/app/city.py
```

What does not depend on the storm (the graph, the access paths and the choke-point ranking) is cached for the last eight scopes. Finished runs go to a second SQLite file that refuses updates and deletes (`RETROFITIQ_RUNS_DB`, default `data/local-only/runs.sqlite`). The map reads vector tiles from one static PMTiles file.

## Response times

Measured on one Windows laptop on 17 December 2026 with the FastAPI test client (no network), one sample each.

| Request | Time |
| --- | --- |
| Simulate the corridor, 30 mm (first / again) | 0.45 s / 0.37 s |
| Sensitivity, corridor | 0.25 s |
| Build a city area / its 3D scene (first) | 0.17 s / 0.11 s |
| Simulate / sensitivity for a city area | 0.79 s / 0.53 s |
| Knock-on to neighbours, 60 mm | 0.40 s |
| City catchment c001 run (first / scope cached) | 1.64 s / 0.11 s |
| City catchment list | 0.01 s |
| Optimiser: corridor 9 upgrades / city area 10 upgrades, exhaustive | 0.06 s / 0.11 s |

Frontend build (minified, gzip in brackets): the first load is 288 kB (89 kB), the report chunk 222 kB (68 kB), and the map drawing library 1,118 kB (310 kB) plus its 525 kB worker, loaded only when a map opens. Before splitting the report out, the first load was 510 kB (157 kB).

## Adding a ward

The engine, optimiser, API contracts and most of the interface work from a layered graph and a dataset record, so a new ward should need no contract change. The ingest script is not yet general: it is written for this one corridor.

1. **Ingest.** Copy or parameterise `geospatial/build_corridor.py`. These are hard-coded to 80 Feet Road today: the bounding box, facility names, drain IDs and drain-layer files, the "80 Feet Road" entry rule, output file names, the wind-exposed assets, the nature-based measure sites, and hydraulic values copied position by position from the synthetic corridor (so it handles at most that many drains). Facility types are limited to hospital, clinic and school.
2. **Provenance check.** Load the result with `loader.load_corridor` and `loader.load_upgrades`. Loading fails if a node or edge value has no provenance class, an edge points at a missing node, or an upgrade lacks an ordered low/base/high cost with a source note. The check confirms that every value is labelled, not that the label is true: a person has to verify that `REAL_SOURCE_GEOMETRY` values come from the cited source.
3. **Register.** Add a `Dataset` entry in `backend/app/datasets.py` with its own version string, limitations and notes, and add the source files and checksums to `simulation-engine/data/manifest.json` (the script currently overwrites that file, so merge by hand).
4. **Pictures.** The 2D maps and the 3D view draw from the assets' coordinates. Building outlines and streets for areas opened from the City map come from `geospatial/city/shapes.sqlite` (`geospatial/build_shapes.py`).
5. **Check.** Run the test suites and record the new dataset's results by hand before showing them.

A large ward also meets the optimiser limit below, and a much larger network has not been performance tested.

## Adding a hazard

1. Write a deterministic model module in `simulation-engine/src/` (`heat_model.py` is the pattern): read the hazard value and the exposed assets, and return the same `normal`/`stressed`/`failed` states or a reduced capacity, so the existing cascade carries the effect. Keep thresholds in `config.py`, marked with a provenance class.
2. Combine it in `scenario.py`.
3. Add the input to the request schema and backend model, list it in the parameters and assumptions returned by `backend/app/simulate.py`, and add the control in the interface. This is a contract change: update schemas, mocks, types and tests together and bump the version in `contracts/api.md`.

Response states and reasons are shared, so a new hazard does not need a new response shape unless it reports its own indicator.

## Replacing assumptions with calibration data

| Data needed | Replaces | What it would allow |
| --- | --- | --- |
| Surveyed drain sections, levels and condition | Assumed capacity, storage and the unlimited capacity of an upgraded drain | Overflow volumes that mean something; a finite upgraded capacity |
| Flow directions and catchment boundaries (drain survey and a terrain model) | Assumed drain order, catchment areas, road-to-drain and facility-to-drain links | A defensible cascade path |
| Utility feeder records | The single substation assumed to serve every facility | Real power dependencies |
| Full road network and traffic | One route per facility | Detours and alternative access |
| Rain gauge records with observed water-logging and road closures | The runoff coefficient and the 30 m3 road-blocking proxy | Calibration, then testing against events held back from it |
| Tendered or schedule-of-rates costs and site surveys | City-wide drain rate and assumed substation and nature-based costs and effects | Plans that could be budgeted |
| Facility enrolment and patient numbers, with permission | Assumed people served | Equity weighting based on evidence |

Changing a value in the data files changes results without code changes, but each replacement needs its provenance class updated and a new dataset version.
