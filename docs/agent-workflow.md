# Three-Laptop Agent Workflow

## The shared workspace model

- GitHub repository: shared source code and review history.
- `AGENTS.md`: common operating instructions.
- `PROJECT_CONTEXT.md`: product definition, scope and guardrails.
- `STATUS.md`: current milestone, merged work, blockers and next task.
- `docs/decisions.md`: approved architectural decisions.
- `contracts/`: shared communication/data contracts.
- GitHub Issues/Projects: task ownership, acceptance criteria and blockers.
- Pull requests: review and merge boundary.

Agents do not automatically share chat history, local files or model memory. Every new agent session must load the shared files and inspect the latest Git state.

## Start-of-task checklist (every laptop)

1. `git fetch origin`.
2. Switch to the assigned branch and integrate latest `origin/main` according to the team's branch policy.
3. Read `AGENTS.md`, `PROJECT_CONTEXT.md`, `STATUS.md`, relevant decisions and contracts.
4. Inspect the current code and tests; do not assume the task is unimplemented.
5. Read the GitHub Issue and confirm inputs, outputs, file ownership and acceptance criteria.
6. State the intended files to change before editing.

## End-of-task checklist

1. Run relevant tests and record exact commands/results.
2. Check `git diff` and ensure no unrelated files changed.
3. Confirm output matches contracts and labels source/assumption classes correctly.
4. Commit small, focused changes and push the assigned branch.
5. Open a PR against `main` with summary, tests, run steps, assumptions and limitations.
6. Do not mark complete until reviewed and merged.
7. Integration owner updates `STATUS.md` after merge.

## Shared contract freeze

Before parallel feature work, review and commit:
- `contracts/asset.schema.json`
- `contracts/hazard.schema.json`
- `contracts/network.schema.json`
- `contracts/scenario.schema.json`
- `contracts/adaptation.schema.json`
- `contracts/simulation-result.schema.json`
- `contracts/api.md`

Any breaking contract change requires an explicit review and coordinated updates.

## 30-minute agent evaluation

| Agent | Bounded test task | Pass criteria |
|---|---|---|
| Claude Code | Create a FastAPI route and Pydantic schema from `contracts/api.md` on a disposable branch | Valid imports, route matches contract, at least two tests, no edits outside owned files |
| DeepSeek Harness | Implement one runoff-volume calculation and one capacity-limited node-balance function on a disposable branch | Correct units, deterministic results, at least six focused tests, no hidden global state |
| GLM-5.3 | Parse one provided KML/GeoJSON fixture, report CRS/geometry/counts and write a valid clipped GeoJSON fixture | Preserve source IDs, report invalid geometries, include provenance metadata, no unsupported hydraulic inference |

Evaluate first-pass correctness, test coverage, contract adherence, integration effort and response time. Reassign or reduce tasks based on evidence, not model branding.

## Pull request rules

- One ownership domain per PR where practical.
- No direct commits to `main` by coding agents.
- Include tests and run commands.
- Include any schema changes and downstream impact.
- No `.env`, API keys, credentials, model weights, caches or unlicensed large data.
- Human integration owner reviews and merges.

## Synchronisation cadence

At task start: fetch and read status. During the hackathon: check the task board at agreed intervals and communicate blockers immediately. After each merge: other laptops fetch the new `main` before dependent work. Before the demo: freeze changes and run the entire vertical slice on the designated demo laptop.

## Fallback

If one laptop or agent becomes unavailable, its work can be reassigned from the issue and current branch. The other agents must not overwrite unmerged work; inspect the last pushed commits and reassign file ownership explicitly.
