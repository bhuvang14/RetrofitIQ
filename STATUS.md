# RetrofitIQ — Shared Development Status

> Update this file when work is merged into the shared integration branch. Do not mark locally generated or unreviewed code as complete.

**Integration owner: TBD, to be filled by project lead**

## Current state (2026-12-17)

A screening-level prototype. `main` holds pull requests up to #12. The branch `chore/final-completion` adds the Bengaluru 3D view, knock-on to neighbouring areas and the completion checks; it is **not merged** until its pull request is reviewed. Detail: `PROGRESS.md`; demo: `docs/DEMO.md`.

Built (items marked † are on `chore/final-completion`):

- [x] Deterministic engine: rainfall, drainage, road proxy, facility access, heat, wind rules, air-quality indicators, adaptation optimiser (exhaustive to 12 upgrades, greedy above).
- [x] 80 Feet Road corridor with mapped locations, assumed engineering values and per-value provenance.
- [x] API contract 1.9.
- [x] Six module screens and the City map screen, with limitations panel and report export.
- [x] City-wide catchment store: 167 derived catchments, map tiles, stored runs.
- [x] Opening any mapped drain as an area with its own 3D view.
- [x] Sourced drain cost ranges, three nature-based measures, equity weighting, ranked retrofit table, portfolio comparison.
- [x] Copilot with five allow-listed tools, rate limit, optional demo token and output caps (tested with a mocked client only).
- [x] CORS and API address from environment variables; deployment files and guide (not deployed).
- [x] Offline plan view and recorded demo.
- [x] Bengaluru 3D view with all simulation layers †
- [x] Knock-on from one area to its neighbours †
- [x] Automated demo rehearsal, offline and online; accessibility and console check on every screen †
- [x] Screenshots and a demo video in `docs/images/` †

Not done:

- [ ] Integration owner named; contracts and ADR-009 to ADR-016 approved.
- [ ] Copilot tried against the live model service.
- [ ] Model validation against observations (no observed data is used).
- [ ] Deployment.
- [ ] Licence.
- [ ] Rehearsal by a person on the demo laptop and projector.
- [ ] Everything else that needs a person: `docs/TODO-human.md`.

## Test results (17 December 2026, `chore/final-completion`)

| Suite | Result |
|---|---|
| Backend | 181 passed |
| Engine and geospatial | 453 passed |
| Frontend | 42 passed, build OK |
| Browser end-to-end (live backend, local only, not in CI) | 7 passed; 8 with the online rehearsal (`REHEARSAL_ONLINE=1`) |

## Open items

- No surveyed drain capacities, flow directions or power links.
- Costs are screening estimates from city-wide figures; the substation and nature-based costs are assumed.
- `hazard_model.network_from_graph` files a facility's drain link with the road–drain links. The backend filters it out of the dependency list; the engine owner should fix it at source.
- Old commits still hold one laptop's local paths (see `docs/tooling.md`); history was not rewritten.

## Knowledge-graph health

The graph is a navigation aid and may be incomplete; do not treat a missing edge as proof that no dependency exists.
