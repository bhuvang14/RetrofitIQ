# Frontend — RetrofitIQ

One React + TypeScript (Vite) application.

## Run and test

See `../docs/end-to-end.md`.

## What is here

Dataset and upgrade selection, rain and budget inputs with validation, loading and error states, a schematic network view, t0–t3 replay, per-step impact lists, before/after comparison and provenance labels. There is no map, heat input, copilot or report view.

## Rules

- Do not implement rainfall, drainage, flood-impact or cost-benefit calculations in React.
- Do not create frontend-only risk scores.
- Do not infer hydraulic connections from map proximity.
- Keep `src/types.ts` aligned with the schemas in `../contracts/`.
