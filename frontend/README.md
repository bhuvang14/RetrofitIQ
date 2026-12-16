# Frontend — RetrofitIQ

One React + TypeScript (Vite) application.

## Run

Start the backend first (see `../backend/README.md`), then:

```bash
cd frontend
npm install
npm run dev     # http://localhost:5173, proxies /api to 127.0.0.1:8000
npm test
npm run build
```

Without a backend, set `VITE_USE_MOCK=true` to show the saved example response. The screen says that inputs are not simulated. In PowerShell: `$env:VITE_USE_MOCK='true'; npm run dev`.

## What is here

Rain and budget inputs with validation, loading and error states, a schematic corridor view, t0–t3 replay, per-step impact lists, before/after comparison and provenance labels. There is no map, copilot or report view.

## Rules

- Do not implement rainfall, drainage, flood-impact or cost-benefit calculations in React.
- Do not create frontend-only risk scores.
- Do not infer hydraulic connections from map proximity.
- Keep `src/types.ts` aligned with the schemas in `../contracts/`.
