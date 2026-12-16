# POST /api/simulate

One call that returns the baseline cascade, the cascade after budgeted upgrades, and their comparison.

| File | Content |
|---|---|
| `simulate-request.schema.json` | Request schema |
| `simulate-response.schema.json` | Response schema |
| `simulate-mock-request.json` | Example request |
| `simulate-mock-response.json` | Example response |

Regenerate both examples with `python backend/tools/generate_simulate_mock.py` (needs `networkx`).

The example response comes from running `simulation-engine/src` on a synthetic six-drain/road corridor. The network, the costs and the upgrade choice are invented; only the step outputs are computed by the engine.

## Status and open points

Proposed; needs approval from the integration owner.

1. **Path.** `api.md` puts endpoints under `/api/v1`. This one is `/api/simulate`, as requested. It should either move to `/api/v1/simulate` or be listed in `api.md` as an exception.
2. **Overlap.** `scenario.schema.json` and `simulation-result.schema.json` describe a two-call flow with intensity blocks. The engine takes total depth plus duration, so this contract follows the engine. The existing schemas are unchanged.
3. **Upgrade selection.** The engine applies upgrades by name but has no costs, budget or selection logic. The backend must add these; `selection_method` states which method produced the result.
4. **Upgrade effect.** The engine treats an upgraded drain as having unlimited capacity. This is optimistic and should be replaced by a declared capacity.
5. **Not finite.** The engine can return infinite utilisation. The backend must send `null`, because JSON has no infinity.

## Errors

Invalid input returns HTTP 422 with `error_code`, `message`, optional `field_errors` and `request_id`, as in `api.md`.
