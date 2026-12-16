# RetrofitIQ finishing work — progress

Branch: `feat/hackathon-finish`, not pushed or merged.

## Next step
Human follow-ups in `docs/TODO-human.md`; then push and merge `feat/hackathon-finish`. The interface now offers only `koramangala_80ft_real` (mapped locations, assumed engineering values), built by `geospatial/build_corridor.py`; the synthetic networks are test fixtures.

## Checklist
- [x] 1. Baseline test run; skipped engine tests reviewed
- [x] 2. Saved simulate mock matches the backend (already passing at start)
- [x] 3. Frontend install, test, build (already passing at start)
- [x] 4. Geospatial tests (20 cases; upgrade catalogue validation added to the loader)
- [x] 5. Provenance: repo already uses exactly the five classes, so no relabelling; scenario inputs get provenance in task 10
- [x] 6. Optimiser tests; fixed NaN/infinite inputs; fixed hardened pump failing on power loss
- [x] 7. Engine optimiser in the backend, with the three strategies compared
- [x] 8. Geospatial corridor is the default dataset (older datasets kept)
- [x] 9. Rain + heat tests (engine and API)
- [x] 10. Contract v1.1 (schemas, mock, models, types, tests)
- [x] 11. Wind (engine and API; UI with task 17)
- [x] 12. Air quality (engine and API; UI with task 17)
- [x] 13. Compound presets (engine and API; UI with task 17)
- [x] 14. Repair hours, facility weights, ambulance route, +20% rain, sensitivity (endpoint and script)
- [x] 15-20. App shell and modules 1, 2, 3, 5, 6
- [x] 21. Limitations panel
- [x] 22. Frontend tests per module and a live browser walk (`npm run e2e`)
- [x] 23-24. Copilot
- [x] 25-30. Docs, STATUS, scripts, demo, CI, graph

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
- The saved mock now uses the corridor at 20 mm with a 6,000,000 INR budget, so every number in it
  differs from the earlier synthetic-corridor example. That is a change of dataset, not of model.
- Defaults were chosen so choices matter: 20 mm (exact best differs from highest-risk-first);
  storm preset 25 mm with an 80 km/h gust.
- In some storms no affordable upgrade helps, because fallen trees are not cleared by any upgrade.
- Two existing tests were updated, not loosened: `temperature_c` is now a valid field (an
  out-of-range value is rejected instead), and the engine-failure test patches the new import.
- On Windows run the frontend tests from a path with an upper-case drive letter, or Vitest
  loads itself twice.
- The default scenario runs once on load, so every module shows one shared result.
- The plan view uses the synthetic coordinates and no map tiles, so it works offline.
- Overflow can rise with upgrades (protected drains pass water on); the UI says so.
- Copilot uses the Anthropic SDK (model claude-opus-5-5, override RETROFITIQ_COPILOT_MODEL), key from ANTHROPIC_API_KEY only. Tested with a mocked client; not run against the live service (no key here).
- Copilot answers quoting a figure that no tool returned are withheld; numbers written as words are not checked.
- The copilot endpoint has no authentication or rate limit: anyone who can reach the server can spend the key.
- No `make` on the development laptop, so the one-command script is `scripts/dev.sh`.
- CI runs backend, engine and frontend tests and the build; the browser test is local only.
- The five skipped engine tests had expectations that no longer matched the test fixture
  (head drain widened, hospital spur moved to D2). They were corrected from the model rules and
  re-enabled. No tests are skipped now.

## Provenance mapping
| Class | Used for |
|---|---|
| `REAL_SOURCE_GEOMETRY` | mapped positions, street names and road connectivity on the real corridor |
| `ESTIMATED_ATTRIBUTE` | facility priority weights (mirror engine defaults), real-corridor drain costs |
| `SYNTHETIC_ASSET` | asset ids, layers, links, coordinates |
| `USER_ASSUMPTION` | capacities, storage, areas, power loads, substation and synthetic costs, thresholds, all scenario inputs |
| `MODELLED_OUTPUT` | every engine result |

## Hackathon finishing tasks (branch `feat/hackathon-finish`, not merged)
- [x] 1. Machine-specific files untracked; tooling folders documented (`docs/tooling.md`)
- [x] 2. Copilot rate limit, optional demo token, output caps (ADR-009)
- [x] 3. CORS origins and API base address from environment variables
- [x] 4. Sourced drain cost ranges; plan re-checked at low and high costs (ADR-010)
- [x] 5. Bioswale, permeable paving, retention buffer; portfolio comparison (ADR-011)
- [x] 6. Equity weighting by assumed people; ranked retrofit table (ADR-012)
- [x] 7. Greedy search above 12 upgrades, method reported (ADR-013)
- [x] 8. Street map with offline plan-view fallback
- [x] 9. Dashboard demo flow: sliders, impact figures, staged map, ranked table, guided demo
- [x] 10. Retry and slow-backend states, 3D fallback, asset list with sources, larger text
- [x] 11. Qualitative check against public flood reports: too coarse to confirm or refute (`docs/validation.md`)
- [x] 12. Scaling notes: adding a ward or hazard, and calibration data needed (`docs/architecture.md`)
- [x] 13. Deployment configuration and `docs/DEPLOY.md`; production build checked locally, not deployed
- [x] 14. README rewritten; screenshots are a placeholder and no licence is chosen
- [x] 15. Demo script re-checked, including with external network blocked; pitch notes (`docs/PITCH-NOTES.md`)
- [x] 16. Human follow-ups (`docs/TODO-human.md`)

## Latest test results
| Suite | Result |
|---|---|
| Backend | 154 passed |
| Engine + geospatial | 395 passed |
| Frontend | 39 passed, build OK |
| Browser end-to-end (live backend) | 2 passed |
