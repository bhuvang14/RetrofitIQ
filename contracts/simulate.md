# POST /api/simulate (contract version 1.1)

One call returns the canonical scenario result: the baseline cascade, the cascade after upgrades, and everything derived from them. The dashboard, report and copilot all read this one result.

| File | Content |
|---|---|
| `simulate-request.schema.json` | Request schema |
| `simulate-response.schema.json` | Response schema (the canonical scenario result) |
| `sensitivity-response.schema.json` | `POST /api/sensitivity` response; same request body |
| `areas-response.schema.json` | `GET /api/v1/areas`: datasets, presets and editable defaults |
| `simulate-mock-request.json` | Example request |
| `simulate-mock-response.json` | Example response |

The example response is a real backend response; regenerate it with `python backend/tools/generate_simulate_mock.py`.

## Hazards

| Field | Unit | Bounds | Inactive when |
|---|---|---|---|
| `rainfall.rain_depth_mm` | mm | 0 to 500 | 0 |
| `temperature_c` | degC | -10 to 60 | omitted or null |
| `wind_speed_kmh` | km/h gust | 0 to 250 | omitted or null |
| `aqi` | CPCB index | 0 to 500 | omitted or null |

`preset` (`custom`, `heavy_rain`, `storm`, `hot_still_day`) is a label; the hazard fields decide what runs. `active_hazards` in the response lists what ran.

## Compatibility

A version 1.0 request is still valid and behaves as before. The 1.0 response fields are all still present. Version 1.1 adds `preset`, `active_hazards`, `inputs`, `strategies`, `drainage`, `affected_assets`, `dependencies`, `cascade_events`, `accessibility`, `recovery`, `choke_points`, `indicators`, `limitations`, `validation_status`, `network.assets[].code/lat/lon` and the `repair_crew_hours` comparison row. A client that rejects unknown response fields must move to the 1.1 schema.

## Status and open points

Proposed; needs approval from the integration owner.

1. **Path.** `api.md` puts endpoints under `/api/v1`. This one is `/api/simulate`, as requested.
2. **Overlap.** `scenario.schema.json` and `simulation-result.schema.json` describe an earlier two-call design. This contract follows the engine.
3. **Upgrade selection** (automatic) uses the engine's `adaptation_sim`: least service loss, then lowest cost. `selection_method` is `ADAPTATION_SIM_EXHAUSTIVE`, or `USER_SELECTED` when `upgrade_ids` is given.
4. **Upgrade effect.** An upgraded drain is treated as having unlimited capacity. This is optimistic, and it can push overflow downstream.
5. **Drain state.** A drain's state is judged on its own catchment, so a drain can report overflow and still be `normal`.
6. **Not finite.** `null` is sent for unbounded capacity or utilisation, because JSON has no infinity.

## Errors

Invalid input returns HTTP 422 with `error_code`, `message`, `field_errors` and `request_id`, as in `api.md`. An engine failure returns HTTP 500 without internal details.
