# RetrofitIQ finishing work — progress

Branch: `feat/finalize-integration` (not to be merged into `main` without the integration owner).

## Next step
Phase 2, task 10: contract v1.1 in the backend (`backend/app`, `contracts/`, `frontend/src/types.ts`), including task 8 (corridor as default dataset).

## Checklist
- [x] 1. Baseline test run; skipped engine tests reviewed
- [x] 2. Saved simulate mock matches the backend (already passing at start)
- [x] 3. Frontend install, test, build (already passing at start)
- [x] 4. Geospatial tests (20 cases; upgrade catalogue validation added to the loader)
- [x] 5. Provenance: repo already uses exactly the five classes, so no relabelling; scenario inputs get provenance in task 10
- [x] 6. Optimiser tests; fixed NaN/infinite inputs; fixed hardened pump failing on power loss
- [ ] 7. Real optimiser in backend (integration already present; strategies comparison still to add)
- [ ] 8. Backend runs on the geospatial corridor
- [ ] 9. Rain + heat tests (engine done; API tests with task 10)
- [ ] 10. Contract v1.1
- [ ] 11. Wind (engine and tests done; API/UI to come)
- [ ] 12. Air quality (engine and tests done; API/UI to come)
- [ ] 13. Compound presets (engine tests done; API/UI to come)
- [ ] 14. Repair hours, weights, ambulance route, +20% rain, sensitivity
- [ ] 15-20. App shell and modules 1, 2, 3, 5, 6
- [ ] 21. Limitations panel
- [ ] 22. Frontend tests and end-to-end smoke test
- [ ] 23-24. Copilot
- [ ] 25-30. Docs, STATUS, scripts, demo, CI, graph

## Decisions and assumptions
- The branch starts from `feature/next-step`, not from `main`: the brief's description predates the
  frontend-backend integration and real optimiser, which are only on that branch.
- `git pull --rebase` would rewrite pushed commits and need a force push, which is not allowed.
  If `origin/main` moves, it is merged into this branch instead.
- Checkpoints stage everything except `graphify-out/`, `CLAUDE.md` and `.claude/` (local tooling);
  the graph is committed separately in task 30.
- New engine module `src/scenario.py` runs every active hazard through the one cascade.
- Heat-sensitive: both substations. Wind: trees at three spur roads, overhead line at the STP
  substation, debris at three drains. All `USER_ASSUMPTION` flags in the corridor data.
- Wind: gust strictly above 60 km/h; debris removes 30% of exposed drain capacity. A hardened
  substation or drain ignores wind; road hardening does not clear a fallen tree.
- AQI bands are CPCB's; the demand and repair multipliers are our assumptions.
- The five skipped engine tests had expectations that no longer matched the test fixture
  (head drain widened, hospital spur moved to D2). They were corrected from the model rules and
  re-enabled. No tests are skipped now.

## Provenance mapping
| Class | Used for |
|---|---|
| `REAL_SOURCE_GEOMETRY` | nothing yet: no sourced geometry is in the repo |
| `ESTIMATED_ATTRIBUTE` | facility priority weights (mirror engine defaults) |
| `SYNTHETIC_ASSET` | asset ids, layers, links, coordinates |
| `USER_ASSUMPTION` | capacities, storage, areas, power loads, costs, thresholds, all scenario inputs |
| `MODELLED_OUTPUT` | every engine result |

## Latest test results
| Suite | Result |
|---|---|
| Backend | 62 passed |
| Engine + geospatial | 344 passed, 0 skipped |
| Frontend | 13 passed, build OK |
| Browser end-to-end (from before this branch) | 2 passed |
