# POST /api/simulate

One call that returns the baseline cascade, the cascade after budgeted upgrades, and their comparison.

| File | Content |
|---|---|
| `simulate-request.schema.json` | Request schema |
| `simulate-response.schema.json` | Response schema |
| `areas-response.schema.json` | `GET /api/v1/areas` response schema |
| `simulate-mock-request.json` | Example request |
| `simulate-mock-response.json` | Example response |

Implemented by `backend/app`. The example response is a real backend response; regenerate it with `python backend/tools/generate_simulate_mock.py`. Run instructions and limitations are in `docs/end-to-end.md`.

## Status and open points

Proposed; needs approval from the integration owner.

**Changed since first proposed:** the request has a new optional field, `upgrade_ids`, so that a user can choose upgrades. Requests without it behave as before. Unknown, repeated or over-budget choices return 422. `selection_method` is then `USER_SELECTED`.

1. **Path.** `api.md` puts endpoints under `/api/v1`. This one is `/api/simulate`, as requested.
2. **Overlap.** `scenario.schema.json` and `simulation-result.schema.json` describe a two-call flow with intensity blocks. The engine takes total depth plus duration, so this contract follows the engine.
3. **Upgrade selection** is a placeholder (`PLACEHOLDER_EXHAUSTIVE_SEARCH`) until the adaptation optimiser exists. It ranks by service loss, then blocked roads, then overflow, then cost.
4. **Upgrade effect.** The engine treats an upgraded drain as having unlimited capacity. This is optimistic, and it can push the overflow downstream: upgrading both drains in the 60 mm example is worse than upgrading neither.
5. **Drain state.** The engine judges a drain's state on its own catchment, so a drain can report overflow and still be `normal`.
6. **Not finite.** The backend sends `null` for infinite utilisation, because JSON has no infinity.

## Errors

Invalid input returns HTTP 422 with `error_code`, `message`, `field_errors` and `request_id`, as in `api.md`. An engine failure returns HTTP 500 without internal details.
