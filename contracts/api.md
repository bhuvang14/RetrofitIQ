# API Contract — RetrofitIQ

All endpoints are served by the same FastAPI application under `/api/v1`. Responses are JSON. Define Pydantic request/response models from these contracts. The frontend and AI copilot must call the same domain services.

## Implemented endpoints

The backend serves these. The planned endpoints further down, under "Original plan", are not built.

| Method | Path |
|---|---|
| GET | `/health` |
| GET | `/api/v1/areas`, `/api/v1/areas/{area_id}`, `/api/v1/areas/{area_id}/scene` |
| POST | `/api/v1/areas/{area_id}/spread` |
| POST | `/api/simulate`, `/api/sensitivity` |
| GET, POST | `/api/copilot/status`, `/api/copilot` |
| GET | `/api/v1/city/catchments`, `/api/v1/city/catchments/{catchment_id}/provenance`, `/api/v1/city/runs/{run_id}` |
| POST | `/api/v1/city/simulate` |

## Original plan

### Planned endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness and build/model version |
| GET | `/api/v1/areas` | List available study areas and provenance summary |
| GET | `/api/v1/areas/{area_id}/map` | Return GeoJSON layers with stable IDs and provenance properties |
| GET | `/api/v1/areas/{area_id}/summary` | Counts, data gaps and available capabilities |
| GET | `/api/v1/areas/{area_id}/network` | Graph metadata, IDs, directions, assumptions and validation status |
| POST | `/api/v1/scenarios` | Validate and create an immutable scenario |
| POST | `/api/v1/scenarios/{scenario_id}/run` | Execute the deterministic simulator and return `run_id` + results |
| GET | `/api/v1/runs/{run_id}` | Fetch a complete traceable result |
| POST | `/api/v1/scenarios/compare` | Compare a baseline run with an intervention variant |
| POST | `/api/v1/copilot/chat` | Invoke allow-listed AI tools and return result-grounded explanation |

## Create scenario

`POST /api/v1/scenarios`

Request follows `scenario.schema.json`. Example:

```json
{
  "area_id": "aoi_demo_01",
  "event": {
    "hazard_type": "EXTREME_RAINFALL",
    "blocks": [
      {"intensity_mm_h": 40, "duration_min": 15},
      {"intensity_mm_h": 70, "duration_min": 15}
    ],
    "source_class": "USER_ASSUMPTION",
    "description": "Illustrative test event; not an official forecast"
  },
  "model": {
    "routing": "DAG_BUCKET_BALANCE_V1",
    "time_step_seconds": 60,
    "road_impact_threshold_m3": 20,
    "model_version": "1.0.0"
  },
  "overrides": {}
}
```

Response should include `scenario_id`, `status` and warnings. The example inputs are software-test placeholders, not local rainfall guidance.

## Run scenario

`POST /api/v1/scenarios/{scenario_id}/run`

Response must follow `simulation-result.schema.json` and include:
- `run_id`, `scenario_id`, `model_version`, `dataset_version`;
- aggregate metrics and per-catchment/node/road outputs;
- assumptions and warnings;
- result hash or other reproducibility identifier where implemented.

## Compare scenarios

`POST /api/v1/scenarios/compare`

Request must specify `baseline_run_id` and `variant_run_id`. Return both IDs, compared metrics, absolute deltas, relative deltas where baseline is non-zero, and assumptions. If a baseline metric is zero, return `not_applicable` for a relative percentage rather than dividing by zero.

## Copilot

`POST /api/v1/copilot/chat`

Minimum allow-listed tools for P0/P1:
- `get_area_summary(area_id)`
- `run_climate_simulation(scenario_request)`
- `compare_interventions(baseline_run_id, variant_run_id)`

Dependency analysis may be an internal service invoked by the simulation before it becomes a separate public tool. Tool arguments must be validated. The response must identify run IDs and the fields supporting numerical claims. Never accept model-generated SQL, shell commands, Python code or arbitrary file paths.

## Errors

Use consistent JSON errors with `error_code`, safe human-readable `message`, optional `field_errors`, and `request_id`. Do not expose stack traces or secrets. Reject invalid units, NaN/infinity, unknown asset IDs and out-of-range values.

## Contract version

The implemented contract is **1.9**. Changes since 1.1 are recorded in `docs/decisions.md`.

- Areas from the city map (1.8, additive): an `area_id` of the form `area_<drain id>` works wherever a dataset
  id does, without being listed. `GET /api/v1/areas/{area_id}` returns one item of the areas response and
  `GET /api/v1/areas/{area_id}/scene` its 3D scene (`area-scene.schema.json`). A drain with no facility
  nearby answers `404 NOT_FOUND`.

- City store (1.7, additive): the simulate result adds `provenance_summary` (counts of input values by
  provenance class; `null` for networks without labels) and its `schema_version` is `1.6.0`. New endpoints,
  with schemas `city-*.schema.json`: `GET /api/v1/city/catchments`,
  `GET /api/v1/city/catchments/{catchment_id}/provenance`, `POST /api/v1/city/simulate` and
  `GET /api/v1/city/runs/{run_id}`. Unknown ids answer `404 NOT_FOUND`.

- Search method (1.6): the simulate result adds `intervention.optimiser_method`; above 12 candidate
  upgrades it is `ADAPTATION_SIM_GREEDY`. `schema_version` is `1.5.0`.

- Equity (1.5): the simulate request accepts `equity_weighting`. The result adds `equity`,
  `intervention.ranking` and the `people_affected` comparison metric; `schema_version` is `1.4.0`.

- Nature-based measures (1.4): upgrade options add `category` (`grey` or `nature_based`), `measure_type` and
  `effect_note`. The simulate result adds `intervention.portfolios` (best grey-only, nature-only and mixed plans)
  and `intervention.effect_scenarios` (the plan at low and high effects); `schema_version` is `1.3.0`.

- Upgrade costs (1.3): every upgrade option in `GET /api/v1/areas` and `POST /api/simulate` adds `cost_low_inr`,
  `cost_high_inr` and `cost_basis`; `cost_inr` is the base estimate. The simulate result adds
  `intervention.cost_scenarios` (the optimiser's plan at the low and high estimates) and its
  `schema_version` is `1.2.0`.

- Copilot: `GET /api/copilot/status` adds `token_required`. When a demo token is configured, `POST /api/copilot`
  needs the `X-Demo-Token` header and answers `401 DEMO_TOKEN_REQUIRED` without it. It answers
  `429 RATE_LIMITED` with `Retry-After` when one caller asks too often.

- Knock-on to neighbouring areas (1.9, additive): `POST /api/v1/areas/{area_id}/spread` with
  `area-spread-request.schema.json` returns `area-spread-response.schema.json`. It lists only assets outside
  the area that are worse with the area's water and failed substations than without them. Areas built from
  the city map only; other ids answer `404 NOT_FOUND`.
