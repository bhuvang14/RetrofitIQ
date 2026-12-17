# RetrofitIQ

**See what a storm does to a Bengaluru neighbourhood's drains, roads, power and services, and which upgrade to pay for first.**

Built by Team Abyss (18) for CODE4CLIMATE, Problem Statement 7: Climate-Resilient Infrastructure and Urban Planning.

![RetrofitIQ 3D view](docs/images/3d-view.png)

> **Screening-level prototype.** Locations are mapped; engineering values are assumed. It is not validated, and no output is a flood forecast, a flood depth, a live warning or a certified design.

**Contents:** [Run it](#run-it-on-your-computer) · [Try this](#a-five-minute-tour) · [Troubleshooting](#troubleshooting) · [What it does](#what-it-does) · [How it works](#how-it-works) · [Data](#data-and-provenance) · [Limitations](#limitations) · [Developers](#for-developers)

## Run it on your computer

### 1. Install two free programs

| Program | Version | Download |
| --- | --- | --- |
| Python | 3.11 or newer | <https://www.python.org/downloads/> — on Windows, tick **Add python.exe to PATH** |
| Node.js | 22.12 or newer (the LTS or 24) | <https://nodejs.org/> |

### 2. Get the code

On the GitHub page press the green **Code** button, choose **Download ZIP**, and unzip it (Windows: right-click the file, **Extract All**). No Git needed.

### 3. Start it

**Windows:** open the unzipped folder and double-click **`start.bat`**. If Windows shows a "protected your PC" box, choose **More info > Run anyway**.

**macOS or Linux:** open a terminal in the unzipped folder and run

```bash
sh start.sh
```

The first run downloads packages, so it needs internet and takes a few minutes. When it is ready, open **<http://localhost:8000>** (Windows opens it for you). Keep the window open while you use the app; close it, or press Ctrl+C, to stop.

### Do I need internet afterwards?

No for the simulations. With internet you also get street-map tiles and 3D buildings; without it the app shows a drawn plan view.

No API key is needed either. Only the optional Copilot screen uses one.

## A five-minute tour

1. **Dashboard:** press **Start guided demo**. Then **Open the 3D view** and **▶ Play** to watch the storm unfold in four steps.
2. **Scenario simulator:** choose the preset **Storm (rain and wind)** and press **Run simulation**.
3. **Dependencies:** step through t0 to t3 to see one failure lead to the next.
4. **Adaptation:** compare grey, nature-based and mixed plans; tick **Weight by people affected**.
5. **Impact report:** run the sensitivity check and download the report.
6. **City map:** press **Run catchment**, click a drain and **Open in dashboard (3D)** to see what that neighbourhood does to the areas around it.

The full script with expected figures is in [`docs/DEMO.md`](docs/DEMO.md).

## Troubleshooting

| Problem | What to do |
| --- | --- |
| "Python is not installed" or "Node.js is not installed" | Install it from the table above, then close the window and start again so it is found |
| Packages fail to download | Check your internet connection; on office or college networks try a phone hotspot |
| "address already in use" on port 8000 | Close the other program using it, or an earlier RetrofitIQ window |
| Build fails with an error about the Node version | Update Node.js |
| Map is blank or shows a plan view | No internet; the app still works |
| Something broke in setup | Delete `backend/.venv` and `frontend/node_modules`, then start again |
| Cannot run it at all | Open [`docs/demo/index.html`](docs/demo/index.html) for recorded results |

## What it does

| Screen | What you get |
| --- | --- |
| Dashboard | Rain and budget controls, people and services affected, the cascade on a map and in 3D, ranked retrofits |
| Scenario simulator | Rain, temperature, wind and air quality, thresholds and repair times, with presets |
| Dependencies | The failure replayed in four stages, and the choke points that matter most |
| Copilot | Questions answered from the same backend results (optional) |
| Adaptation | The best upgrades within a budget, with cost ranges and equity weighting |
| Impact report | Sensitivity check and a downloadable HTML report |
| City map | Bengaluru's primary and secondary drains: run a catchment or open a neighbourhood |

![Upgrade portfolios](docs/images/portfolios.png)
![City map](docs/images/city-map.png)

More screenshots and a [demo video](docs/images/demo.webm) are in [`docs/images/`](docs/images/).

## How it works

```mermaid
flowchart LR
  OSM[OpenStreetMap and OpenCity drain layers] --> Files[Data files with provenance labels]
  Files --> Engine[Python simulation engine: drainage, cascade, heat, wind, optimiser]
  Engine --> API[FastAPI backend]
  API <--> UI[React interface: maps and 3D]
  LLM[Language model, optional] <--> API
```

All engineering numbers are calculated by the engine; the screens only display them, and the language model never calculates. Up to 12 upgrades every affordable combination is tried; above that a greedy search is used and the result says so. More: [`docs/architecture.md`](docs/architecture.md).

## Data and provenance

Every asset and parameter carries one of five labels:

| Label | Meaning |
| --- | --- |
| `REAL_SOURCE_GEOMETRY` | Locations, street names and road connectivity from a cited map source |
| `ESTIMATED_ATTRIBUTE` | Estimated from a stated basis, such as drain costs |
| `SYNTHETIC_ASSET` | Invented assets |
| `USER_ASSUMPTION` | Chosen by us: capacities, flow direction, power links, thresholds, people served, nature-based effects |
| `MODELLED_OUTPUT` | Anything calculated by a run |

Every figure and source: [`docs/data-sources.md`](docs/data-sources.md).

**Attribution**

- Map data and street-map tiles © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (ODbL).
- Stormwater drain layers from [OpenCity](https://data.opencity.in/dataset/bengaluru-stormwater-drains-maps), reported as public domain; not re-checked.
- 3D buildings when online: [OpenFreeMap](https://openfreemap.org), © OpenMapTiles.
- Drain costs: [Citizen Matters, 2021](https://citizenmatters.in/cag-report-stormwater-drains-master-plan-encroachment/) and [Newslaundry, 2022](https://www.newslaundry.com/2023/12/15/2023/12/07/2022/09/13/bengaluru-floods-anatomy-of-a-drainage-system-gone-horribly-wrong).

## Limitations

- Not validated against observations ([`docs/validation.md`](docs/validation.md)).
- Drain capacities, storage, catchment areas and flow direction are assumed, not surveyed.
- Road blocking is a proxy rule on drain overflow, not flood depth or extent.
- Which substation, drain and road each facility depends on is assumed.
- An upgraded drain is treated as having unlimited capacity, which is optimistic.
- Costs are screening estimates, not quotes; substation and nature-based costs have no source.
- People-affected figures are assumed by service type.
- The Copilot has only been tested with a mocked model.

## For developers

```bash
scripts/dev.sh setup   # virtualenv and npm packages
scripts/dev.sh test    # backend, engine, frontend tests and build
scripts/dev.sh run     # development servers at http://localhost:5173
scripts/dev.sh e2e     # browser tests
```

Without Git Bash: [`docs/end-to-end.md`](docs/end-to-end.md). Deployment: [`docs/DEPLOY.md`](docs/DEPLOY.md).

**Copilot (optional):** copy `.env.example` to `.env` and set `ANTHROPIC_API_KEY`. Never commit `.env`.

| Folder | Contents |
| --- | --- |
| `frontend/` | React application |
| `backend/` | FastAPI application |
| `simulation-engine/` | Deterministic engine and tests |
| `geospatial/` | Map data, ingest scripts and upgrade catalogues |
| `contracts/` | Shared schemas and API description |
| `docs/` | Architecture, methods, data, demo and deployment |
| `visuals-and-pitch/` | Diagrams and pitch material |
| `graphify-out/`, `.claude/`, `.opencode/` | Developer tooling, not needed to run ([`docs/tooling.md`](docs/tooling.md)) |

## Team

| Member | Work |
| --- | --- |
| [Abhayraj Anegundi](https://github.com/Abhayraj0Anegundi) | API contracts, backend, web app, integration and testing |
| [Bhuvan G](https://github.com/bhuvang14) | Geospatial corridor, data loader, upgrade catalogue, repository host |
| [Karthika](https://github.com/Karthika-K27) | Upgrade optimiser, sensitivity tests, pitch and visuals |
| [Nathan](https://github.com/Phoenix2577) | Simulation engine: rainfall, drainage, cascading failures, heat |

## Status and licence

Current state and test counts: [`STATUS.md`](STATUS.md). No licence has been chosen yet.
