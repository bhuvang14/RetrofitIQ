# Developer tooling in this repository

None of these folders is part of the application. Removing them does not change how it builds or runs.

| Path | What it is | Tracked |
|---|---|---|
| `graphify-out/` | A generated map of the code (files and how they call each other) used by coding agents. Rebuild with `graphify update .`. | The graph and report only; the cache, note export, local paths and dated backups are ignored |
| `.claude/` | Settings and skills for Claude Code | Yes, shared by the team |
| `.opencode/`, `opencode.json` | The same for OpenCode | Yes, shared by the team |

## Secrets

Keys are read from environment variables only (`.env.example` lists them). `.env` files and key files are ignored.

On 2026-12-17 the working tree and the full git history (59 commits) were searched for common key formats
(Anthropic, OpenAI, Google, AWS, GitHub, Slack and private-key blocks). Nothing was found. This is a
pattern search, not a guarantee.

Three files removed from tracking on that date (`graphify-out/.graphify_python`, `.graphify_root`,
`.graphify_build_state.json`) still exist in older commits. They hold local folder paths, including a
Windows user name, and no credentials. History was not rewritten.
