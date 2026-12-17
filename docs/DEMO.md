# Demo script

About 8 minutes. All figures below are **modelled** results at model defaults: mapped locations, **assumed** engineering values. If you change an input or the data, re-run `python backend/tools/record_demo.py` and update them.

## Before you start

```bash
scripts/dev.sh setup   # once, needs internet for packages
scripts/dev.sh run     # backend on :8000, app on http://localhost:5173
```

No runtime network access is needed. Three things use it if available: street map tiles from OpenStreetMap (the dashboard falls back to the drawn plan view when offline, and the "Plan view" button does the same by hand), 3D buildings from OpenFreeMap (offline, the 3D view shows drains and labels without them) and the optional copilot, only when `ANTHROPIC_API_KEY` is set.

![Dashboard with no internet](images/dashboard-offline.png)

The storyline below is rehearsed automatically, offline and online, by `frontend/e2e/demo-rehearsal.spec.ts` (`REHEARSAL_ONLINE=1` adds the online run). That checks the app and the figures, not your timing.

## Storyline

1. **What is real.** Say it first: road locations, street names and connections, drain lines, four facilities and one substation come from OpenStreetMap and OpenCity drain layers. They are not field-verified. Drain capacities and flow direction, which asset affects which, wind exposure and costs are `USER_ASSUMPTION`; facility priority weights are `ESTIMATED_ATTRIBUTE`; everything on screen after a run is `MODELLED_OUTPUT`. Open the limitations panel.
2. **Dashboard** (module 1). Press "Start guided demo" for the storm, the cascade stage by stage, then the fix. The rain and budget sliders re-run the model; clicking an upgrade in the ranked table zooms the map to it. Point at the banner and the provenance badges.
3. **Run the storm** (module 2, preset "Storm (rain and wind)", 25 mm and 80 km/h).
4. **Replay t0 to t3** (module 3). These are model stages, not clock time: baseline, direct stress (drains fill, debris), cascade (roads blocked by the proxy rule), service impact (facilities lost).
5. **Name the bottleneck.** In the ranked choke points, the substation is listed first, tied with two road points at the same score.
6. **Set a budget and compare strategies** (module 5, default INR 5 crore). Costs are screening estimates with a range, not quotes. Say that the drain rate is a published city-wide figure applied to the mapped reach length, and that the substation cost is assumed.
7. **Show the upgraded scenario** side by side in module 3. Say plainly that the optimiser minimises service loss, not overflow: an upgraded drain passes water downstream, so some plans raise total overflow.
8. **Copilot** (module 4, only with a key). Ask "Which facilities lose road access?" and open the tool call it made. Without a key the panel says it is unavailable and nothing else changes.
9. **Report** (module 6). Run the sensitivity check, download the HTML report.
10. **Limitations and next steps.** Not validated; engineering values are assumed. Next: surveyed drainage and road data, calibration against observed flooding, verified costs.

## Three scripted scenarios

Budget INR 5,00,00,000 (5 crore) throughout; dataset "80 Feet Road (mapped locations)".

| Scenario | Service loss | Facilities lost | Roads blocked (proxy) | Drain overflow (m3) | Spent (INR) | Selected |
|---|---|---|---|---|---|---|
| Heavy rain (30 mm) | 14 → 8 | 2 → 1 | 4 → 2 | 517 → 461 | 23,500,000 | UPG-R05 (drain D6) |
| Storm (25 mm, 80 km/h) | 30 → 20 | 4 → 3 | 5 → 5 | 481.5 → 481.5 | 3,200,000 | UPG-R06 (substation) |
| Hot still day (46 °C, AQI 250) | 30 → 0 | 4 → 0 | 0 → 0 | 0 → 0 | 3,200,000 | UPG-R06 (substation) |

Talking point for heavy rain: fixing the highest risk first spends INR 4.9 crore and leaves service loss at 12, and buying the cheapest first spends INR 4.33 crore and leaves it at 14; trying every affordable combination spends INR 2.35 crore and reaches 8.

Second talking point, cost uncertainty: at the low cost estimates the best heavy-rain plan changes to drains D2, D3 and D4 (INR 1.92 crore, service loss 6). At the high estimates the plan does not change. The storm and hot-day plans are the same at low, base and high costs.

Third talking point, nature-based measures (module 5, "Grey, nature-based or mixed"): at base assumptions no nature-only plan restores a service, and the best plan is grey. If the measures work as well as the high assumption, the best heavy-rain plan becomes permeable paving, the retention buffer and drain D3 (INR 3.77 crore, service loss 0). Say that this depends entirely on assumed effects that need a site study.

Equity (module 5, "Weight by people affected"): the people numbers are assumed by service type. Turning it on changes the loss figures (heavy rain 14 → 8 becomes 9.6 → 2.7) but not the best plan in any of the three scenarios. Say so. People relying on lost facilities: heavy rain 650 → 150, storm 1,750 → 1,150, hot still day 1,750 → 0.

## Offline fallback

If the live stack fails, open [`docs/demo/index.html`](demo/index.html) in any browser. It is self-contained and shows the recorded results of the three scenarios, with inputs, provenance caveats and limitations. The raw results are the `.json` files beside it. Say that these are recordings, not a live run. A backend test fails if they no longer match the model.
