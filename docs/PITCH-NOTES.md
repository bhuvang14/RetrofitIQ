# Pitch cheat-sheet

CODE4CLIMATE, Problem Statement 7. Team Abyss (18).

## Headline result

> In a modelled 30 mm, one-hour storm on the 80 Feet Road corridor, the best plan within INR 5 crore is to enlarge one drain (D6, about INR 2.35 crore). Modelled service loss falls from 14 to 8 and disrupted road segments from 4 to 2. Spending INR 4.9 crore on the highest direct risks first only reaches 12.

Say with it: locations are mapped, engineering values are assumed, the model is not validated, and the cost is a screening estimate. The figures come from `docs/demo/heavy_rain.json`; regenerate with `python backend/tools/record_demo.py` if anything changes.

## The six judging criteria

| Criterion | What to show | Be honest that |
| --- | --- | --- |
| Relevance | All three asks in one run: climate stress (rain, heat, wind, air quality), cascading failure across drains, roads, power and facilities, and cost against benefit of upgrades including nature-based buffers | Resilient zoning is not modelled |
| Originality | Follows failure to the service people lose, not only to the flooded spot; the plan is re-checked at low and high costs and effects; every value shows where it came from | |
| Implementation | Working React and FastAPI app, one shared result for every screen, contract schemas, automated tests, a 3D view, offline fallbacks | Not deployed; the copilot has not been run against a live model |
| Reasoning | Deterministic engine; every affordable combination is tried; the language model only calls the same services and calculates nothing | The road-blocking rule is a proxy, not flood depth |
| Scalability | New ward = ingest, provenance checks, register a dataset; same API | The ingest script is specific to this corridor today; above 12 upgrades the search is greedy and may not find the best plan |
| Clarity | Guided demo, before and after, a ranked table tied to the map | |
| Transparent data use | Five provenance classes on screen, cited cost sources, limitations panel | Public flood reports were too coarse to confirm or refute the flagged locations |

## Other results to have ready

| Question | Answer (modelled) |
| --- | --- |
| Storm with 80 km/h wind? | Hardening the substation (INR 32 lakh) takes service loss from 30 to 20 |
| Hot still day, 46 °C? | The same upgrade takes it from 30 to 0 |
| What if costs are wrong? | At low costs the heavy-rain plan becomes drains D2, D3 and D4 (INR 1.92 crore, loss 6); at high costs it does not change |
| Why not nature-based? | At base assumptions no nature-only plan restores a service; with strong assumed effects a mixed plan reaches 0 (INR 3.77 crore) |
| Does equity change the plan? | Not in these three scenarios; the people numbers are assumed |

## Likely hard questions

- **Is this real data?** Locations and road connectivity are from OpenStreetMap and OpenCity. Capacities, flow direction, power links, people and most costs are not.
- **Will this street flood?** The tool does not say. It shows where assumed capacity is exceeded in a screening model.
- **What do you need to make it usable?** Surveyed drain sections and flow directions, utility feeder records, observed water-logging with rainfall, and real cost estimates (`docs/architecture.md`).
