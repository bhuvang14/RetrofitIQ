# Integration notes and compatibility checklist

> **Historical (16 December 2026).** The geospatial data, upgrade catalogue and integration it waits for have since been merged. Current state: `STATUS.md`.

## Part 2: current optimiser behaviour

| Question | Answer |
|----------|--------|
| How is `evaluate()` called? | `adaptation_sim._evaluate_plan` deep-copies the graph, sets `node["upgrade"] = upgrade.name` on each target, and calls `evaluate(copied_graph, hazard, upgrades={names})`. The empty plan is also evaluated through `evaluate`. |
| How are upgrades represented? | Frozen dataclass `Upgrade(name, cost, targets)`. `targets` is a tuple of graph node IDs. Names must be unique. A node may be targeted by only one upgrade. |
| How is the budget enforced? | `optimise_upgrades` skips combinations whose cost sum is above `budget` (tolerance `1e-9`). Greedy rules add an upgrade only when it fits the remaining budget. A negative budget raises `ValueError`. |
| How is service loss calculated? | By `cascade_engine.evaluate(...).service_loss`, which sums the priority weights of unreachable, unpowered or over-capacity facilities. The optimiser does not calculate loss itself. |
| How are strategies compared? | `compare_strategies` runs the exhaustive search and both greedy rules on the same graph, hazard, upgrades and budget. Result: `StrategyComparison(optimum, cheapest_first, highest_direct_risk_first)`. |

## Part 3: geospatial integration checklist

Status as of 2026-12-16: `geospatial/` and `upgrades.json` are **not present**
on any remote branch (`main`, `feat/sim-engine`, `feat/data-optimisation`,
`feature/api-integration`, `feature/api-ui`). No integration test has run yet.
Do not invent data. Use this checklist when Bhuvan's work is merged.

### Format checks

- [ ] Confirm how the graph loader returns the graph (for example a NetworkX
      `Graph` or a serialised node/edge list). `evaluate` needs a NetworkX
      `Graph` or a `hazard_model.Network`.
- [ ] Confirm node IDs are stable strings and match upgrade targets exactly.
- [ ] Confirm each node has the `layer` attribute with values `drainage`,
      `road`, `power` or `critical_service`.
- [ ] Confirm drain nodes carry `capacity_m3s`, `storage_m3`, `area_ha`,
      `upstream` / `downstream` and `node_type` / `power` where needed.
- [ ] Confirm roads have a `drain` link, facilities have access and power
      links, and one road edge has `entry=True`.
- [ ] Read `upgrades.json` and confirm the field names for ID, cost and target.

### Upgrade and cost checks

- [ ] Every upgrade target exists in the loaded graph. Raise `ValueError` on a
      missing node. Suggested check: compare `{t for u in upgrades for t in u.targets}`
      with `graph.nodes`.
- [ ] Upgrade IDs are unique.
- [ ] Costs are finite numbers and `>= 0`. Reject missing or `null` cost; do not
      treat it as zero.
- [ ] Budget and costs use the same currency unit (for example INR).
- [ ] Check target uniqueness. The current optimiser rejects two upgrades that
      target the same node.

### Contract gap to resolve with the API owner

The adaptation contract on `feature/api-integration`
(`contracts/adaptation.schema.json`) describes an intervention with
`intervention_id`, `type` (`INCREASE_DRAIN_CAPACITY`, `ADD_NODE_STORAGE`,
`REDUCE_RUNOFF_COEFFICIENT`), `target_asset_id`, `parameter_change`,
`cost_class` and optional `cost_inr`. The current simulation engine only
supports a named upgrade that protects a node from failure; it does not apply
numeric changes to capacity, storage or runoff.

- [ ] Agree which intervention types map to the engine's upgrade rule.
- [ ] For numeric parameter changes, agree a separate engine change with the
      simulation-engine owner. Do not change `cascade_engine.py` in this branch.

### Run checks once data arrives

- [ ] Run `optimise_upgrades` on the loaded graph with a storm hazard and
      several budgets (for example low, medium, high).
- [ ] Assert every returned plan has `cost <= budget`.
- [ ] Assert no selected node ID is outside the graph.
- [ ] For a small catalogue, independently enumerate all affordable subsets
      through `evaluate` and confirm the optimiser returns the same least-loss,
      then lower-cost plan.
- [ ] Confirm the loader graph is unchanged after the run.
