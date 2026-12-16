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

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, use the graph before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. For a precise structural lookup, run a terse `file:line` command — `graphify def NAME`, `graphify callers NAME` / `graphify callees NAME` (add `--depth 3` for callers of callers), `graphify chain FROM TO`, `graphify importers FILE`, `graphify tests NAME`, or `graphify outline FILE`; `callers` already cross-checks with rg, so do not grep again to confirm. Use `graphify query "<question>"` for a broad question about how a feature spans files. Read raw files only for the lines these commands point to. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
