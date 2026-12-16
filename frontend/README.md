# Frontend — RetrofitIQ

One React + TypeScript (Vite) application.

## Run

```bash
cd frontend
npm install
npm run dev     # http://localhost:5173
npm test
npm run build
```

## Mock and real backend

The app uses `../contracts/simulate-mock-response.json` by default. To call a backend at `http://127.0.0.1:8000`:

```bash
VITE_USE_MOCK=false npm run dev
```

In mock mode the results do not change with the inputs, and the screen says so.

## What is here

Rain and budget inputs, a schematic corridor view, t0–t3 replay, before/after comparison and provenance labels. No backend for `POST /api/simulate` exists yet. There is no map, copilot or report view.

## Rules

- Do not implement rainfall, drainage, flood-impact or cost-benefit calculations in React.
- Do not create frontend-only risk scores.
- Do not infer hydraulic connections from map proximity.
- Keep `src/types.ts` aligned with the schemas in `../contracts/`.
