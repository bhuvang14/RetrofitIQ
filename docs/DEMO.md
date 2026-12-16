# Demo script

About 8 minutes. All figures below are **modelled** results on **synthetic** data at model defaults. If you change an input or the data, re-run `python backend/tools/record_demo.py` and update them.

## Before you start

```bash
scripts/dev.sh setup   # once, needs internet for packages
scripts/dev.sh run     # backend on :8000, app on http://localhost:5173
```

No runtime network access is needed. The only outside call is the optional copilot, and only when `ANTHROPIC_API_KEY` is set.

## Storyline

1. **What is real.** Say it first: only the road name, 80 Feet Road, is real. No geometry, survey or municipal data is used. Layout and assets are `SYNTHETIC_ASSET`; capacities, drain directions, power links, thresholds and costs are `USER_ASSUMPTION`; facility priority weights are `ESTIMATED_ATTRIBUTE`; everything on screen after a run is `MODELLED_OUTPUT`. Open the limitations panel.
2. **Baseline dashboard** (module 1). Point at the banner, the corridor map, the provenance badges.
3. **Run the storm** (module 2, preset "Storm (rain and wind)", 25 mm and 80 km/h).
4. **Replay t0 to t3** (module 3). These are model stages, not clock time: baseline, direct stress (drains fill, debris), cascade (roads blocked by the proxy rule), service impact (facilities lost).
5. **Name the bottleneck.** In the ranked choke points, the head drain is first.
6. **Set a budget and compare strategies** (module 5, INR 6,000,000). Costs are illustrative.
7. **Show the upgraded scenario** side by side in module 3. Say plainly that total drain overflow goes *up* in the storm: upgraded drains pass water downstream. Service loss still falls.
8. **Copilot** (module 4, only with a key). Ask "Which facilities lose road access?" and open the tool call it made. Without a key the panel says it is unavailable and nothing else changes.
9. **Report** (module 6). Run the sensitivity check, download the HTML report.
10. **Limitations and next steps.** Not validated; no real data. Next: surveyed drainage and road data, calibration against observed flooding, verified costs.

## Three scripted scenarios

Budget INR 6,000,000 throughout; dataset "80 Feet Road".

| Scenario | Service loss | Facilities lost | Roads blocked (proxy) | Drain overflow (m3) | Spent (INR) | Selected |
|---|---|---|---|---|---|---|
| Heavy rain (30 mm) | 33 → 19 | 5 → 3 | 6 → 3 | 567 → 707 | 5,200,000 | UPG-001, 002, 003 |
| Storm (25 mm, 80 km/h) | 33 → 23 | 5 → 4 | 7 → 5 | 481.5 → 671.5 | 5,200,000 | UPG-001, 002, 003 |
| Hot still day (46 °C, AQI 250) | 33 → 0 | 5 → 0 | 0 → 0 | 0 → 0 | 5,300,000 | UPG-005, 006 |

Talking point for the third: ranking by direct risk or by price changes nothing (33 → 33); trying every affordable combination finds the plan that brings the loss to 0.

## Offline fallback

If the live stack fails, open [`docs/demo/index.html`](demo/index.html) in any browser. It is self-contained and shows the recorded results of the three scenarios, with inputs, provenance caveats and limitations. The raw results are the `.json` files beside it. Say that these are recordings, not a live run. A backend test fails if they no longer match the model.
