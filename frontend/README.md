# Frontend — RetrofitIQ

One React + TypeScript (Vite) application.

## Run and test

See `../docs/end-to-end.md`.

## What is here

Six modules (dashboard, scenario simulator, dependency engine, copilot, adaptation, impact report) over one scenario result, with a limitations panel, provenance labels and an offline plan view of the corridor.

## Rules

- Do not implement rainfall, drainage, flood-impact or cost-benefit calculations in React.
- Do not create frontend-only risk scores.
- Do not infer hydraulic connections from map proximity.
- Keep `src/types.ts` aligned with the schemas in `../contracts/`.
