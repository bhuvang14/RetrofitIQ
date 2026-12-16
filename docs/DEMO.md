# Demo script

About 8 minutes. All figures below are **modelled** results at model defaults: mapped locations, **assumed** engineering values. If you change an input or the data, re-run `python backend/tools/record_demo.py` and update them.

## Before you start

```bash
scripts/dev.sh setup   # once, needs internet for packages
scripts/dev.sh run     # backend on :8000, app on http://localhost:5173
```

No runtime network access is needed. The only outside call is the optional copilot, and only when `ANTHROPIC_API_KEY` is set.

## Storyline

1. **What is real.** Say it first: road locations, street names and connections, drain lines, four facilities and one substation come from OpenStreetMap and OpenCity drain layers. They are not field-verified. Drain capacities and flow direction, which asset affects which, wind exposure and costs are `USER_ASSUMPTION`; facility priority weights are `ESTIMATED_ATTRIBUTE`; everything on screen after a run is `MODELLED_OUTPUT`. Open the limitations panel.
2. **Baseline dashboard** (module 1). Point at the banner, the corridor map, the provenance badges.
3. **Run the storm** (module 2, preset "Storm (rain and wind)", 25 mm and 80 km/h).
4. **Replay t0 to t3** (module 3). These are model stages, not clock time: baseline, direct stress (drains fill, debris), cascade (roads blocked by the proxy rule), service impact (facilities lost).
5. **Name the bottleneck.** In the ranked choke points, the substation is first.
6. **Set a budget and compare strategies** (module 5, INR 6,000,000). Costs are illustrative.
7. **Show the upgraded scenario** side by side in module 3. Say plainly that in heavy rain total drain overflow goes *up*: upgraded drains pass water downstream. Service loss still falls.
8. **Copilot** (module 4, only with a key). Ask "Which facilities lose road access?" and open the tool call it made. Without a key the panel says it is unavailable and nothing else changes.
9. **Report** (module 6). Run the sensitivity check, download the HTML report.
10. **Limitations and next steps.** Not validated; engineering values are assumed. Next: surveyed drainage and road data, calibration against observed flooding, verified costs.

## Three scripted scenarios

Budget INR 6,000,000 throughout; dataset "80 Feet Road (mapped locations)".

| Scenario | Service loss | Facilities lost | Roads blocked (proxy) | Drain overflow (m3) | Spent (INR) | Selected |
|---|---|---|---|---|---|---|
| Heavy rain (30 mm) | 14 → 6 | 2 → 1 | 4 → 3 | 517 → 743 | 4,900,000 | UPG-R02, R03, R04 |
| Storm (25 mm, 80 km/h) | 30 → 20 | 4 → 3 | 5 → 5 | 481.5 → 481.5 | 3,200,000 | UPG-R06 (substation) |
| Hot still day (46 °C, AQI 250) | 30 → 0 | 4 → 0 | 0 → 0 | 0 → 0 | 3,200,000 | UPG-R06 (substation) |

Talking point for heavy rain: fixing the highest risk first spends INR 5,600,000 and leaves service loss at 14; trying every affordable combination spends INR 4,900,000 and reaches 6.

## Offline fallback

If the live stack fails, open [`docs/demo/index.html`](demo/index.html) in any browser. It is self-contained and shows the recorded results of the three scenarios, with inputs, provenance caveats and limitations. The raw results are the `.json` files beside it. Say that these are recordings, not a live run. A backend test fails if they no longer match the model.
