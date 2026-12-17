# Architecture Decision Records

Record material decisions here. Do not silently change them. A proposed change should state the reason, affected contracts/modules, migration plan and tests.

## ADR-001 — One integrated application

**Status:** Accepted for hackathon.  
**Decision:** One React application and one modular FastAPI backend. The simulator, map, dependency analysis, intervention planner, copilot and reports are workspaces within the same product.  
**Reason:** Reduce integration and deployment overhead while keeping domain modules independently testable.

## ADR-002 — Engineering calculations are deterministic

**Status:** Accepted.  
**Decision:** Runoff, drainage balance, road flags, accessibility and intervention deltas are calculated by deterministic backend functions. The LLM may invoke allow-listed tools and explain results but may not create numeric results.  
**Reason:** Reproducibility, auditability and protection against fabricated claims.

## ADR-003 — One rainfall vertical slice first

**Status:** Accepted for P0.  
**Decision:** Implement one user-defined extreme-rainfall scenario for one data-ready micro-area. Defer other hazards until the end-to-end P0 workflow passes.  
**Reason:** A complete, testable engineering chain is stronger than several partial hazard dashboards.

## ADR-004 — Screening model, not calibrated flood prediction

**Status:** Accepted.  
**Decision:** Use a documented runoff estimate and simplified directed drainage volume balance. Road effects are modelled disruption proxies. Do not claim validated depth, calibrated hydraulic results or operational warning capability.  
**Reason:** Required local rainfall, drainage capacity, terrain, boundary conditions and calibration are not yet established.

## ADR-005 — Local versioned dataset and lightweight persistence first

**Status:** Accepted for 24-hour prototype.  
**Decision:** Use a pinned local GeoJSON/JSON bundle and JSON/SQLite for scenario runs. Add PostGIS only if it can be set up and tested early without blocking P0.  
**Reason:** Minimise setup risk and retain an offline-capable demo.

## ADR-006 — One source of truth for contracts and IDs

**Status:** Accepted.  
**Decision:** Shared schemas in `contracts/` define asset, hazard, network, scenario, adaptation and simulation-result structures. All modules preserve IDs and versions.  
**Reason:** Prevent three-laptop integration drift.

## ADR-007 — Human-controlled integration

**Status:** Accepted.  
**Decision:** Separate feature branches and file ownership; pull requests into `main`; one human integration owner reviews and merges.  
**Reason:** Avoid conflicting agent edits and preserve a working integration baseline.

## ADR-008 — AI is optional to the engineering core

**Status:** Accepted.  
**Decision:** The standard UI can run simulations without an LLM. Configure one runtime copilot provider, with a rule-based/direct UI fallback. Development coding agents are not runtime copilots.  
**Reason:** Prevent provider outages or tool errors from disabling the main demo.

## ADR-009 — Protect the copilot endpoint (contract 1.2)

**Status:** Proposed; needs the integration owner.  
**Decision:** `POST /api/copilot` has a per-caller rate limit, an optional shared demo token and output-token caps, all set by environment variables. With no token set the endpoint stays open for local development. `GET /api/copilot/status` adds `token_required`.  
**Reason:** It is the only endpoint that spends money.  
**Affected:** backend `guard.py`, `main.py`, `copilot.py`; copilot screen; `contracts/api.md`, `copilot-response.schema.json`. **Tests:** `backend/tests/test_guard.py`, the copilot access-code tests.  
**Limits:** counts are kept in memory per process; a shared token is not user authentication.

**In short:** the one endpoint that spends money gets a per-caller rate limit, an optional shared access code and an output cap. **If rejected:** remove those and the access-code field; a deployed copilot with a key would then be open to anyone, so it should stay switched off in public.

## ADR-010 - Upgrade costs carry a range and a basis (contract 1.3)

Status: Proposed (needs the integration owner's approval).

The placeholder costs were about ten times below published Bengaluru drain figures. Drain upgrades are now priced as a published city-wide rate times the mapped reach length (base Rs 10.7 crore/km, range 3.9 to 11.3; see `data-sources.md`). The substation stays an assumption.

- The catalogue holds `cost_low_inr`, `cost_base_inr`, `cost_high_inr`, `cost_provenance` and `cost_basis`; the loader requires all of them.
- API options keep `cost_inr` (the base) and add `cost_low_inr`, `cost_high_inr`, `cost_basis`. The result adds `intervention.cost_scenarios`; `schema_version` is 1.2.0.
- The optimiser runs on base costs and is re-run at the low and high estimates to show whether the plan changes.
- The real dataset's default budget is Rs 5 crore and its version is `koramangala-80ft-real-0.2`.

**In short:** drain costs come from published city-wide figures with a low and high, and the plan is re-checked at both. **If rejected:** costs revert to another basis (the earlier placeholders were about ten times too low), and the cost range, `cost_scenarios` and contract 1.3 fields go; every spend and plan figure in the demo changes.

## ADR-011 - Nature-based measures (contract 1.4)

Status: Proposed (needs the integration owner's approval).

A bioswale, permeable paving and a retention buffer are upgrades that act on one drain's catchment: they remove a share of its own runoff and peak flow, and add storage. They are held in the drain node's `measures` attribute and apply only when selected, so they can be combined with that drain's grey upgrade.

- Mass balance holds per drain; rain reaching the drains plus intercepted rain equals the runoff without measures.
- The model stores only water above a drain's capacity, so storage upstream of a drain that never fills has no effect.
- API options add `category`, `measure_type`, `effect_note`; the result adds `intervention.portfolios` and `intervention.effect_scenarios`; `schema_version` is 1.3.0; dataset version `koramangala-80ft-real-0.3`.
- Effects and costs are assumptions with ranges. At base values no nature-only plan restores a service on this corridor.

**In short:** a bioswale, permeable paving and a retention buffer are added as upgrades with assumed effects and costs. **If rejected:** they and the portfolio and effect comparisons are removed; only grey upgrades remain, and the problem statement's nature-based option is no longer shown.

## ADR-012 - Equity weighting (contract 1.5)

Status: Proposed (needs the integration owner's approval).

`equity_weighting` scales each facility's priority weight by its assumed people over the average facility's people, so the unit stays priority points and the service type still counts. The result reports people relying on lost facilities, the weights, the plan under the other setting, and every upgrade ranked alone. `schema_version` is 1.4.0.

People figures are assumptions. On the real corridor the weighting changes the loss figures but not the best plan in the three demo scenarios.

**In short:** an optional switch weights each facility by the assumed number of people relying on it. **If rejected:** the switch, people figures and `people_affected` go; plans in the three demo scenarios do not change.

## ADR-013 - Greedy search above 12 upgrades (contract 1.6)

Status: Proposed (needs the integration owner's approval).

No new dependency. Exact search up to 12 candidates, greedy benefit-per-rupee above; see `architecture.md`. The result adds `intervention.optimiser_method` (`ADAPTATION_SIM_EXHAUSTIVE` or `ADAPTATION_SIM_GREEDY`), and `selection_method` takes the same values for automatic choices; `schema_version` is 1.5.0.

**In short:** above 12 candidate upgrades a greedy search replaces trying every combination, and the result says which ran. **If rejected:** larger catalogues need another method or a cap on candidates; catalogues of 12 or fewer are unaffected.

## ADR-014 - Valley network (Phase 1 of scaling)

Status: Proposed (needs the integration owner's approval).

- `loader.load_corridor` accepts one file or several that share the `retrofitiq.layered_corridor.v1` schema. No contract change.
- Drain routing now handles branching networks. The order followed only `upstream`, so at a junction one branch could be processed after the drain it fed and its water was lost. When that order is invalid it is rebuilt from `downstream`. Chains keep their old order, so corridor results are unchanged; only `model_version` and run IDs differ.
- The Koramangala-Challaghatta area is derived from drain connectivity, because no boundary file was obtained.
- Valley files are built by `geospatial/build_valley.py`, a separate script that reuses `build_corridor.py`, so the corridor ingest is untouched.
- `osmium` is needed only to rebuild map data (`geospatial/requirements-etl.txt`).
- One synthetic gateway node joins the main roads leaving the area, because the engine supports a single entry point.

## ADR-015 - City store and catchment runs (Phase 2 of scaling, contract 1.7)

Status: Proposed (needs the integration owner's approval).

- **Store.** Plain SQLite with R*Tree, not PostGIS or SpatiaLite: neither a database server nor the SpatiaLite module was available, and the demo must run offline. The only spatial query needed is a bounding box. A compressed copy is committed (`geospatial/city/city.sqlite.gz`) and unpacked to `data/local-only/` on first use. PostGIS is deferred.
- **Catchments.** No boundary file was obtained, so a catchment is one connected group of primary and secondary drain lines. Its outlet is assumed to be the drain point furthest from the city centre.
- **Scope.** A run loads one catchment, or only what drains into a chosen reach (recursive SQL). The city is never loaded or evaluated in one process.
- **Choke points.** Scoring reads dominators of the access network computed once per scope instead of rerunning the cascade for each asset. The old method is kept, and tests require identical scores. On the valley network it took 367 s against 1.28 s.
- **Tertiary drains** are context only: a count and length per catchment and a map layer.
- **Runs** are stored in SQLite; triggers forbid update and delete. The run ID hashes dataset version, model version and request. No more than 2,000 runs are kept; later ones are computed but not stored.
- **Provenance.** A ledger table counts input values by class for each catchment, and results carry `provenance_summary`.
- **Map.** The City screen uses MapLibre GL with PMTiles (`frontend/public/tiles/city.pmtiles`), read by byte range. The corridor screens keep their Leaflet map.
- **City buildings.** The City screen extrudes building footprints from OpenFreeMap vector tiles (no key), from zoom 13. Viewing only: no result depends on them, and many heights are placeholders.
- **Contract 1.7** is additive: `provenance_summary` on simulate results and four city endpoints.

## ADR-016 - Areas and 3D views from the city map (contract 1.8)

Status: Proposed (needs the integration owner's approval).

- **Area.** A chosen drain, up to 10 reaches upstream of it (downstream too if it has fewer than 6), up to 8 facilities and one route to each. Built on request from the city store; the id names the drain, so nothing is registered or stored.
- **Simplifications.** Water from reaches left out is added to the catchment of the reach it would enter. Road points between junctions that share a drain are merged. Both are stated in the area's limitations.
- **Upgrades** are generated by rule: up to 6 drains (those beside a road and overflowing first) at the corridor's published rate, up to 2 substations, and the corridor's 3 assumed nature-based measures. At most 11, so every plan is still tried.
- **3D.** Building outlines and streets within about 200 m of a drain are committed in map cells (`geospatial/city/shapes.sqlite`, 9 MB). A scene is cut from the cells around the area, with at most 3,000 buildings.
- The corridor keeps its own checked dataset and scene.


## ADR-017 - Bengaluru 3D view and knock-on to neighbouring areas (contract 1.9)

Status: Approved by the user, acting for the integration owner, on 2026-12-17.

- **3D view.** The dashboard's 3D picture is a MapLibre map of Bengaluru in place of the three.js corridor model. Buildings come from OpenFreeMap; asset states, exposed buildings and volumes come from the backend as before. Clicking any mapped drain opens that neighbourhood.
- **Knock-on.** The catchment is run with the same storm twice, with and without water from the chosen area's drains; substations the area's run has failed are failed in the first. The difference outside the area is reported. No engine change.
- **Why not rain on one area only.** Tested on 80 areas, that never overflowed a neighbouring drain, because downstream drains are sized for their whole upstream area.
- **Limits.** No backwater, no exchange between separate drain networks, upgrades are not applied to the knock-on run.
