# Team Roles and File Ownership

The team has three coding-agent environments on three separate laptops. They do not share local files, CPU, RAM or GPU. GitHub and these shared documents synchronise source code and project context; each operator must fetch the latest changes and re-read the relevant instructions.

These are provisional task assignments. Evaluate each agent with the tasks in `docs/agent-workflow.md` before locking responsibilities.

| Laptop / agent | Primary responsibility | Proposed owned paths |
|---|---|---|
| Laptop A — Claude Code | Application, frontend, FastAPI routes and integration | `frontend/**`, `backend/**`, application wiring |
| Laptop B — DeepSeek Harness + DeepSeek V4.1 Flash | Deterministic simulation algorithms and tests | `simulation-engine/src/retrofit_iq/simulation/**`, `simulation-engine/tests/simulation/**` |
| Laptop C — GLM-5.3 | Geospatial ingestion, dataset checks and provenance | `simulation-engine/src/retrofit_iq/geospatial/**`, `simulation-engine/data/**`, `scripts/data/**`, `simulation-engine/tests/geospatial/**` |
| Human integration owner | Contract approval, main-branch integration, scope and final demo | `main`, `contracts/**`, `AGENTS.md`, `PROJECT_CONTEXT.md`, `STATUS.md`, decision approvals |

## Ownership rules

- Confirm the human integration owner with the repository owner/team before feature branches are created. The repository owner may designate this person; do not assume contributor push access includes admin rights.
- Contracts are reviewed by the integration owner. Agents may propose changes via PR, not silently change a schema that another module consumes.
- Claude may wire the API to the simulation package but must not rewrite the simulation equations in route handlers or frontend code.
- DeepSeek owns deterministic functions and tests, not the UI or API schemas.
- GLM owns data preparation and geometry validation, not unreviewed hydraulic direction/capacity assumptions.
- No two agents should own the same core files. If ownership must change, record it in `docs/decisions.md` and this file.

## Git branches after the foundation is merged

- `main` — always-runnable integration baseline.
- `feature/api-ui` — Claude-owned application work.
- `feature/simulation-engine` — DeepSeek-owned numerical engine.
- `feature/geospatial-data` — GLM-owned GIS/data work.

Do not create these feature branches from an outdated base. Create them only after the shared contracts are approved and merged.
