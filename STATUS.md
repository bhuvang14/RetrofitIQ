# RetrofitIQ — Shared Development Status

> Update this file when work is merged into the shared integration branch. Do not mark locally generated or unreviewed code as complete.

**Integration owner: TBD, to be filled by project lead**

## Current state (2026-12-17)

A screening-level prototype with six modules is built, tested and merged into `main` (pull request #5). Detail: `PROGRESS.md`; demo: `docs/DEMO.md`.

- [x] Deterministic engine: rainfall, drainage, road proxy, facility access, heat, wind rules, air-quality indicators, adaptation optimiser.
- [x] Geospatial loader and synthetic corridor with per-value provenance.
- [x] API contract 1.6 with one canonical scenario result.
- [x] Copilot rate limit, optional demo token, output caps; configurable CORS (`feat/hackathon-finish`, not merged).
- [x] Upgrade costs with low/base/high ranges and sources; plan re-checked at low and high costs (`feat/hackathon-finish`, not merged).
- [x] Three nature-based measures with assumed effects; grey, nature-only and mixed comparison (`feat/hackathon-finish`, not merged).
- [x] Equity weighting by assumed people, and a ranked retrofit table (`feat/hackathon-finish`, not merged).
- [x] Greedy search above 12 upgrades (`feat/hackathon-finish`, not merged).
- [x] OpenStreetMap basemap with offline fallback (`feat/hackathon-finish`, not merged).
- [x] Dashboard demo flow with guided demo (`feat/hackathon-finish`, not merged).
- [x] Retry, slow-backend and 3D fallback states; colour-blind-safe map colours (`feat/hackathon-finish`, not merged).
- [x] Qualitative check against public flood reports; inconclusive (`feat/hackathon-finish`, not merged).
- [x] Scaling notes for new wards, hazards and calibration data (`feat/hackathon-finish`, not merged).
- [x] Deployment configuration and guide; not deployed (`feat/hackathon-finish`, not merged).
- [x] README rewritten to match what is built (`feat/hackathon-finish`, not merged).
- [x] Demo script re-checked, pitch notes and human follow-ups (`feat/hackathon-finish`, not merged).
- [x] Six-module interface, limitations panel, report export.
- [x] Copilot with an allow-listed tool set (tested with a mocked client only).
- [x] Setup script, CI workflow, offline demo fallback.
- [x] Merged to `main`.
- [ ] Integration owner approves contracts 1.1 to 1.6 and the `upgrade_ids` request field.
- [ ] Copilot tried against the live model service.
- [ ] Model validation against observations. Not done; no observed data is used.
- [ ] Full demo rehearsal.
- [ ] Everything else that needs a person: `docs/TODO-human.md`.

## Test results

| Suite | Result |
|---|---|
| Backend | 154 passed |
| Engine and geospatial | 395 passed |
| Frontend | 39 passed, build OK |
| Browser end-to-end (live backend, local only, not in CI) | 2 passed |

## Resolved blockers

- Study area: 80 Feet Road, Koramangala, with mapped road, drain, facility and substation locations; engineering values are assumed. The synthetic networks remain only as test fixtures.
- Five skipped cascade tests corrected and re-enabled.
- A hardened pumped drain no longer fails when its substation does.
- The heat model and geospatial loader are connected to the API and interface.

## Open items

- Integration owner not named.
- No surveyed drain capacities, flow directions or power links.
- Costs are screening estimates from city-wide figures; the substation cost is assumed.
- Old commits still hold one laptop's local paths (see `docs/tooling.md`); history was not rewritten.

## Knowledge-graph health

The graphify health check reported **129 dangling edges** and **200 collapsed edges**. Those figures come from the extraction-stage check. After the rebuild on this branch (1548 nodes, 3089 edges), a check of the built `graph.json` shows 0 dangling and 0 collapsed edges; that check cannot see edges dropped before the graph was built.

The graph is a navigation aid and may be incomplete; do not treat a missing edge as proof that no dependency exists.
