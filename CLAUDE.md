# Claude Code Instructions — RetrofitIQ

Before doing any work, read `AGENTS.md` in full. It is the common authority for all agents. Also read `PROJECT_CONTEXT.md`, `STATUS.md`, `docs/architecture.md`, `docs/decisions.md`, `docs/team-roles.md` and the contracts related to your task.

Claude Code's proposed ownership is the application layer: `frontend/**`, `backend/**`, and explicitly assigned integration files. Do not take over the simulation-engine or geospatial-agent-owned modules without coordination.

Important:
- Do not change shared schemas without approval from the human integration owner.
- Do not embed hydrology equations in API route handlers or React components.
- The frontend renders backend results; it does not calculate engineering metrics.
- Keep the single integrated application: one React UI and one modular FastAPI backend.
- AI tool orchestration must call the same backend services used by the UI.
- Work on the assigned feature branch, not directly on `main`.
- Before finishing, run relevant checks, list changed files, explain integration assumptions and open a pull request.

If instructions conflict, follow `AGENTS.md` and the latest approved decision in `docs/decisions.md`; ask the human integration owner to resolve any genuine conflict before implementing a breaking change.
