# Pitch cheat-sheet

CODE4CLIMATE, Problem Statement 7. Team Abyss (18).

## Headline result

> In a modelled 30 mm, one-hour storm on the 80 Feet Road corridor, the best plan within INR 5 crore is to enlarge one drain (D6, about INR 2.35 crore). Modelled service loss falls from 14 to 8 priority points, facilities lost from 2 to 1 and disrupted road segments from 4 to 2: 0.0255 points of loss avoided per INR lakh. Spending INR 4.9 crore on the highest direct risks first only reaches 12.

Say with it: locations are mapped; capacities, flow direction, links and thresholds are assumed; the model is not validated; costs are screening estimates.

## Each number and its assumptions

Run on 17 December 2026 with model `cascade_engine-9f906381`, dataset `koramangala-80ft-real-0.3`. Reproduce with `python backend/tools/record_demo.py` (`docs/demo/heavy_rain.json`) or the app.

| Figure | Value | Rests on |
| --- | --- | --- |
| Storm | 30 mm in 1 hour | Chosen by the user; not a design storm or forecast |
| Service loss | 14 → 8 | Assumed capacities; priority weights per facility |
| Cost of plan | INR 2.35 crore (0.86 to 2.48) | City-wide drain rate from news reports × mapped reach length |
| Benefit per lakh | 6 / 235 = 0.0255 points | As above |
| Plan at low costs | Drains D2, D3, D4; INR 1.92 crore; loss 6 | Low end of the drain rate |
| Plan at high costs | Unchanged, D6; INR 2.48 crore; loss 8 | High end |
| Grey only | D6; loss 8; INR 2.35 crore | |
| Nature-based only | Nothing selected; loss 14 | Assumed effects, no source |
| Mixed | Same as grey (D6) | |
| Mixed, strong nature-based effects | N02, N03, D3; INR 3.77 crore; loss 0 | High end of assumed effects |
| Equity weighting on | Loss 9.6 → 2.7; same plan | People per facility assumed by type |
| Equity on, low costs | Same plan (D6), unlike equity off | |

## The judging criteria

| Criterion | What to show | Be honest that |
| --- | --- | --- |
| Relevance | Climate stress (rain, heat, wind, air quality), failure spreading across drains, roads, power and facilities, cost against benefit including nature-based buffers | Resilient zoning is not modelled |
| Originality | Follows failure to the service people lose and on to neighbouring areas; the plan is re-checked at low and high costs and effects; every value shows its class | |
| Implementation | React and FastAPI, one result for every screen, contract schemas, automated tests, 3D view, City map, offline fallbacks | Not deployed; the copilot has not been run against a live model |
| Reasoning | Deterministic engine; every affordable combination is tried up to 12 upgrades; the language model calculates nothing | The road rule is a proxy, not flood depth |
| Scalability | City map covers 167 derived drain catchments; any mapped drain opens as an area | Areas are built by rule and none has been checked |
| Clarity | Guided demo, step-by-step replay, ranked table tied to the map | |
| Transparent data use | Five provenance classes on screen, cited drain costs, limitations panel | Public flood reports were too coarse to confirm or refute anything |

## Other results to have ready

| Question | Answer (modelled) |
| --- | --- |
| Storm with 80 km/h wind (25 mm)? | Hardening the substation (INR 32 lakh) takes loss from 30 to 20 |
| Hot still day, 46 °C, AQI 250? | The same upgrade takes it from 30 to 0 |
| 20 mm? | Loss 6 → 0 with the D6 drain (INR 2.35 crore) |

Longer answers: `docs/VIVA-QA.md`.
