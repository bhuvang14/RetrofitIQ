# RetrofitIQ

**Climate-resilient infrastructure screening for one Bengaluru neighbourhood.**
Built for CODE4CLIMATE, Problem Statement 7.

RetrofitIQ stresses a small infrastructure network with a climate scenario, follows how one failure leads to the next, and compares what to upgrade first within a budget.

> **Screening-level prototype.** Locations are mapped; engineering values are assumed. It is not validated, and no output is a flood forecast, a flood depth, a live warning or a certified design.

## What we are building

One web application over one FastAPI backend, studying the 80 Feet Road corridor in Koramangala. Every screen reads the same scenario result.

| Module | What it does |
| --- | --- |
| Dashboard | Rain and budget controls, people and services affected, a map of the cascade, a ranked retrofit table and a guided demo |
| Scenario simulator | Rain, temperature, wind speed, air-quality index, thresholds and repair times, with presets |
| Dependencies | Replays the failure in four model stages and ranks choke points |
| Copilot | Answers questions by calling the same backend services (optional, needs an API key) |
| Adaptation | Upgrade plans within a budget, grey against nature-based, equity weighting, cost uncertainty |
| Impact report | Sensitivity check and a downloadable HTML report |

The 3D view is a map of Bengaluru: click any mapped drain to open that neighbourhood, and see what its water and power cuts do to the areas around it.

**Hazards:** rainfall drives a drainage balance and a road-blocking proxy; heat derates heat-sensitive substations; wind applies threshold rules to assumed exposed trees, power lines and drains; air quality adjusts demand and repair time.

**Adaptation:** drain enlargement, substation hardening, bioswale, permeable paving and a retention buffer, each with a low, base and high cost. Up to 12 options every combination is tried; above that a greedy search is used and the result says so.

## How it fits together

```mermaid
flowchart LR
  subgraph Data
    OSM[OpenStreetMap and OpenCity drain layers] --> Build[geospatial/build_corridor.py]
    Build --> Files[Corridor and upgrade files with provenance labels]
  end
  subgraph Backend[FastAPI backend]
    API[API and contracts]
    Engine[Simulation engine: drainage, cascade, heat, wind, optimiser]
    Tools[Copilot tools]
    API --> Engine
    Tools --> Engine
  end
  Files --> Engine
  UI[React interface: six modules, maps, 3D] <--> API
  LLM[Language model, optional] <--> Tools
```

The frontend only displays results; all engineering numbers are calculated in the backend. The language model never calculates metrics.

## Quickstart

Needs Python 3.11 or later and Node 24. From the repository root, in Git Bash, macOS or Linux:

```bash
scripts/dev.sh setup   # virtualenv and npm packages
scripts/dev.sh test    # backend, engine, frontend tests and build
scripts/dev.sh run     # http://localhost:5173
```

PowerShell without Git Bash: [`docs/end-to-end.md`](docs/end-to-end.md).

- The **City map** screen runs one derived drain catchment anywhere in Bengaluru, from a map store committed in the repository.
- Click a drain there and press **Open in dashboard** to see that neighbourhood on all six screens, with its own 3D view.
- No API key is needed. Only the copilot uses one (`ANTHROPIC_API_KEY`, see [`.env.example`](.env.example)).
- Without internet the street map falls back to a drawn plan view.
- If the backend cannot run, open [`docs/demo/index.html`](docs/demo/index.html) for recorded results.
- Demo script: [`docs/DEMO.md`](docs/DEMO.md). Deployment: [`docs/DEPLOY.md`](docs/DEPLOY.md).

## Screenshots

_Not captured yet._ To add them:

1. Run `scripts/dev.sh run` and open `http://localhost:5173` in a window 1920 x 1080, with internet access so the street map loads.
2. Save as `docs/images/dashboard.png` (dashboard after a heavy-rain run), `docs/images/cascade.png` (Dependencies at stage t3), `docs/images/adaptation.png` (Adaptation, grey against nature-based) and `docs/images/3d.png` (the 3D view).
3. For a GIF, record "Start guided demo" from start to finish and save it as `docs/images/demo.gif`.
4. Replace this section with `![Dashboard](docs/images/dashboard.png)` and so on. Keep the map attribution visible.

## Data and provenance

Every asset and parameter carries one of five classes:

| Class | Meaning here |
| --- | --- |
| `REAL_SOURCE_GEOMETRY` | Locations, street names and road connectivity from a cited map source |
| `ESTIMATED_ATTRIBUTE` | Estimated from a stated basis, such as drain costs and facility weights |
| `SYNTHETIC_ASSET` | Invented assets, used in the synthetic test corridor |
| `USER_ASSUMPTION` | Chosen by us: capacities, flow direction, power links, thresholds, people served, nature-based effects |
| `MODELLED_OUTPUT` | Anything calculated by a run |

Sources, checks and every sourced or assumed figure: [`docs/data-sources.md`](docs/data-sources.md) and [`simulation-engine/data/DATA_PROVENANCE.md`](simulation-engine/data/DATA_PROVENANCE.md).

### Attribution

- Map data and street map tiles © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, available under the Open Database License (ODbL).
- Stormwater drain layers from [OpenCity](https://data.opencity.in/dataset/bengaluru-stormwater-drains-maps). Reported as public domain; not re-checked on the dataset page.
- 3D view buildings, when online: [OpenFreeMap](https://openfreemap.org), © OpenMapTiles.
- Drain cost figures: [Citizen Matters, 1 December 2021](https://citizenmatters.in/cag-report-stormwater-drains-master-plan-encroachment/) and [Newslaundry, 13 September 2022](https://www.newslaundry.com/2023/12/15/2023/12/07/2022/09/13/bengaluru-floods-anatomy-of-a-drainage-system-gone-horribly-wrong).

## Limitations

- Not validated against observations. A qualitative check against public flood reports could neither confirm nor refute the flagged locations: [`docs/validation.md`](docs/validation.md).
- Drain capacities, storage, catchment areas and flow direction are assumed, not surveyed.
- Road blocking is a proxy rule on drain overflow, not flood depth or extent.
- Which substation, drain and road each facility depends on is assumed, and only one route to each facility is modelled.
- An upgraded drain is treated as having unlimited capacity, which is optimistic. It can pass more water downstream.
- Costs are screening estimates, not quotes. The substation and nature-based costs and effects have no source.
- People-affected figures are assumed by service type, not census, patient or enrolment data.
- The copilot has been tested with a mocked model client only.

## Scaling to new wards and hazards

The City map already covers the city's primary and secondary drains one catchment at a time, with coarser assumptions than the corridor ([`docs/data-sources.md`](docs/data-sources.md)). A new ward means ingesting its map and drain data, passing the provenance checks and registering a dataset; the API contracts stay the same. The ingest script is currently specific to this corridor, and the 3D view exists only for it. [`docs/architecture.md`](docs/architecture.md) gives the steps, how a new hazard plugs in, and which survey data would replace which assumptions.

## Repository layout

- `frontend/`: the React application.
- `backend/`: the FastAPI application.
- `simulation-engine/`: the deterministic Python engine and its tests.
- `geospatial/`: map ingest, corridor files, upgrade catalogues and loader.
- `contracts/`: shared schemas, examples and the API description.
- `docs/`: architecture, methods, decisions, data, demo and deployment.
- `visuals-and-pitch/`: diagrams and pitch material.

Team workflow and ownership: [`docs/team-roles.md`](docs/team-roles.md) and [`docs/agent-workflow.md`](docs/agent-workflow.md). What the tracked tooling folders are: [`docs/tooling.md`](docs/tooling.md).

## Current status

The six modules, four hazards, optimiser, report export, copilot and 3D view are built and pass their automated tests. Not done: validation against observations, a run of the copilot against a live model, deployment, and a licence choice. Details: [`STATUS.md`](STATUS.md).
