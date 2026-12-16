# RetrofitIQ — Shared Development Status

> Update this file when work is merged into the shared integration branch. Do not mark locally generated or unreviewed code as complete.

## Current phase

Repository preparation / foundation. The current repository is a scaffold; the application implementation has not been verified as present.

## Baseline status

- [x] Repository created and initial folder scaffold committed.
- [x] Shared product definition and agent operating rules drafted in this bootstrap package.
- [x] Initial common data/API contracts drafted in this bootstrap package.
- [ ] Bootstrap package reviewed and merged by repository owner.
- [ ] Agent responsibilities and human integration owner confirmed by the team.
- [ ] Three agent evaluation tasks completed.
- [ ] Study area selected through a documented data-readiness check.
- [ ] Dataset snapshot and provenance manifest created.
- [ ] Frontend shell loads the selected study area.
- [ ] Deterministic P0 simulation implemented and tested.
- [ ] Road-access impact and facility reachability demonstrated.
- [ ] One adaptation variant compared against the baseline.
- [ ] AI copilot calls approved tools and grounds answers in run results.
- [ ] Full integrated demo rehearsed.

## Current P0 milestone

Freeze and merge common contracts, shared instructions and ownership boundaries before parallel feature implementation.

## Active blockers

- Confirm the human integration owner with repository owner/team.
- Inspect candidate Bengaluru data files and select a micro-area only after checking layer overlap, geometry, CRS and network topology.
- Confirm the actual runtime and hardware details of the three laptops; do not assume they share compute.

## Branch plan after foundation merge

- `main` — always-runnable integration baseline.
- `feature/api-ui` — Claude Code application layer.
- `feature/simulation-engine` — DeepSeek Harness simulation layer.
- `feature/geospatial-data` — GLM-5.3 geospatial/data layer.

## Latest merged commit

Not yet recorded for this bootstrap package. The human integration owner should update this after merge.

## Next action

Review the bootstrap PR/package, merge approved shared contracts, then run the 30-minute agent evaluation in `docs/agent-workflow.md`.
