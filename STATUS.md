# RetrofitIQ — Shared Development Status

> Update this file when work is merged into the shared integration branch. Do not mark locally generated or unreviewed code as complete.

**Integration owner: TBD, to be filled by project lead**

## Current state (2026-12-16)

A screening-level prototype with six modules is built and tested on branch `feat/finalize-integration`. **It is not yet merged into `main`** and needs review. Detail: `PROGRESS.md`; demo: `docs/DEMO.md`.

- [x] Deterministic engine: rainfall, drainage, road proxy, facility access, heat, wind rules, air-quality indicators, adaptation optimiser.
- [x] Geospatial loader and synthetic corridor with per-value provenance.
- [x] API contract 1.1 with one canonical scenario result.
- [x] Six-module interface, limitations panel, report export.
- [x] Copilot with an allow-listed tool set (tested with a mocked client only).
- [x] Setup script, CI workflow, offline demo fallback.
- [ ] Review and merge to `main`.
- [ ] Integration owner approves contract 1.1 and the `upgrade_ids` request field.
- [ ] Copilot tried against the live model service.
- [ ] Model validation against observations. Not done; no observed data is used.
- [ ] Full demo rehearsal.

## Test results

| Suite | Result |
|---|---|
| Backend | 125 passed |
| Engine and geospatial | 344 passed, 0 skipped |
| Frontend | 20 passed, build OK |
| Browser end-to-end (live backend, local only, not in CI) | 2 passed |

## Resolved blockers

- Study area: a synthetic corridor named after 80 Feet Road, Koramangala. Only the name is real.
- Five skipped cascade tests corrected and re-enabled.
- A hardened pumped drain no longer fails when its substation does.
- The heat model and geospatial loader are connected to the API and interface.

## Open items

- Integration owner not named.
- No surveyed drainage, road or power data; costs are unverified.
- The copilot endpoint has no authentication or rate limit.
- `graphify-out/.graphify_python` and `.graphify_root` are tracked and hold one laptop's local paths.

## Knowledge-graph health

The graphify health check reported **129 dangling edges** and **200 collapsed edges**. Those figures come from the extraction-stage check. After the rebuild on this branch (1548 nodes, 3089 edges), a check of the built `graph.json` shows 0 dangling and 0 collapsed edges; that check cannot see edges dropped before the graph was built.

The graph is a navigation aid and may be incomplete; do not treat a missing edge as proof that no dependency exists.
