# RetrofitIQ — progress

## Current: final completion pass (branch `chore/final-completion`, not merged)

Next step: review its pull request, then the human follow-ups in `docs/TODO-human.md`.

- [x] Bengaluru 3D view, city areas and knock-on to neighbouring areas
- [x] Report screen loaded on demand; unused three.js dependency removed
- [x] Unreadable bodies and unknown paths answer in the standard error shape
- [x] Demo rehearsal and screen-by-screen accessibility check automated
- [x] Screenshots and demo video captured
- [x] Deployment steps checked locally (nothing deployed)
- [x] Data credits shown in the app; licences recorded in `docs/data-sources.md`
- [x] Documents reconciled with the code (`docs/CONSISTENCY-AUDIT.md`)

| Suite | Result |
|---|---|
| Backend | 181 passed |
| Engine + geospatial | 453 passed |
| Frontend | 42 passed, build OK |
| Browser end-to-end (live backend) | 7 passed; 8 with the online rehearsal |

## Earlier: hackathon finishing tasks (merged in pull request #10)

The record below is from that branch. Where it differs from the section above, the section above is current.

## Decisions and assumptions (as recorded then)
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
- The copilot endpoint gained a rate limit and an optional demo token (ADR-009).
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

