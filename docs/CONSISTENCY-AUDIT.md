# Consistency audit (17 December 2026)

Documents compared with the code and with test runs on `chore/final-completion`. Each row was fixed unless it says otherwise.

| File | It said | Actual |
| --- | --- | --- |
| `STATUS.md` | Many items "`feat/hackathon-finish`, not merged" | Merged in pull request #10 |
| `STATUS.md` | Contract 1.6 | 1.9 |
| `STATUS.md`, `PROGRESS.md` | 154 backend, 395 engine, 39 frontend, 2 browser tests | 181, 453, 42, 7 |
| `STATUS.md` | Six modules merged in pull request #5 | Pull requests up to #12; a City map screen as well |
| `STATUS.md` | "Synthetic corridor" loader as the built dataset | The app uses the mapped corridor; synthetic networks are test fixtures |
| `STATUS.md` | City store, areas, 3D views not listed | Built |
| `STATUS.md` | Demo rehearsal not done | Automated; a rehearsal by a person is still open |
| `STATUS.md` | Graph health figures for an older build | Removed |
| `PROGRESS.md` | Branch `feat/hackathon-finish`, not merged | Merged |
| `PROGRESS.md` | Copilot has no authentication or rate limit | Has a rate limit and optional token |
| `README.md` | Studies one corridor; six screens | City map opens other neighbourhoods |
| `README.md` | Screenshots "Not captured yet" | In `docs/images/` |
| `README.md` | 3D view only for the corridor | Also for any opened area |
| `README.md`, app | No data credits in the app outside the maps; OpenFreeMap not credited in the README | Added |
| `contracts/api.md` | Implemented contract 1.8 | 1.9 |
| `contracts/api.md` | Only three endpoints implemented; the planned `/api/v1/scenarios` list presented first | Implemented list added; old list marked as the original plan |
| `docs/DEMO.md` | Only tiles and copilot use the network | 3D buildings too |
| `docs/architecture.md` | 3D view only for `koramangala_80ft_real` | Any area |
| `docs/end-to-end.md` | Contract 1.1; one dataset; 6 upgrades with "illustrative" costs; copilot unprotected; nothing stored | 1.9; city areas too; 9 upgrades with screening costs; protected; city runs stored |
| `docs/engineering-methodology.md` | Block rainfall, time steps, three intervention types | Constant intensity; other upgrade types. Noted at the top; design text left |
| `docs/DEPLOY.md` | Without CORS origins the site shows its recorded demo | It reports that the backend cannot be reached |
| `docs/DEPLOY.md` | The 3D view is the largest chunk | The map library is |
| `docs/TODO-human.md` | Merge pull request #10; decide on open pull request #3 | Both merged |
| `docs/data-sources.md` | No entry for the tile file, shapes store, upgrade files or map services | Added |
| `visuals-and-pitch/pitch/demo_script.md` | Test-fixture network, costs 10/20/40 | Rewritten for the app |
| `docs/PITCH-NOTES.md` | New ward limited to this corridor's ingest; no City map | Updated |
| `visuals-and-pitch/diagrams/architecture.md` | Geospatial and upgrade list "not yet merged" | Merged |
| `visuals-and-pitch/integration-checklist.md` | Geospatial "not present" | Marked historical |
| `visuals-and-pitch/sensitivity-testing.md`, `diagrams/optimisation-workflow.md` | Fixture tests only; no greedy search | Scope notes added |
| `visuals-and-pitch/pitch/Team18_Abyss_RetrofitIQ.pdf` | Old scenario, figures and test counts | **Not edited**: see `pitch/PDF-UPDATE-NOTES.md` |

Not changed: `docs/decisions.md` ADR-009 to ADR-016 remain "Proposed" (a summary was added under 009 to 013); `docs/team-roles.md`, `docs/agent-workflow.md` and `docs/tooling.md` describe the process and were not audited against code.
