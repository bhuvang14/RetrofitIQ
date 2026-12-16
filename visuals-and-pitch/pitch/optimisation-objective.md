# Optimisation objective and strategy comparison

## Objective

For a fixed budget, choose the set of upgrades that minimises **service loss**:

- Each critical facility has a priority weight (hospital 10, clinic 8 in the
  test fixture).
- Service loss is the sum of the weights of facilities that are unreachable,
  unpowered or over capacity after the storm.
- A plan is allowed only when the sum of its upgrade costs is within the
  budget.

The optimiser checks every affordable combination. When two plans give the
same service loss, it picks the cheaper plan. If cost is also equal, it picks
the lexicographically first list of upgrade names.

## How the three strategies differ

| Strategy | Rule | Strength | Limit |
|----------|------|----------|-------|
| **Optimum (`optimise_upgrades`)** | Test every affordable combination with `evaluate` | Finds the true best plan under the objective | Work grows as `2^N` with `N` upgrades |
| **Cheapest first (`cheapest_first`)** | Sort by cost, add while it fits | Simple and fast | Ignores what the upgrade protects |
| **Highest direct risk first (`highest_direct_risk_first`)** | Sort by direct risk, add while it fits | Targets assets that matter on their own | Direct risk ignores shared causes and upgrades that only help in a storm |

Direct risk is the sum of `cascade_scores` for the upgrade's target nodes. It
is measured with no rain, so it can miss an upgrade that only helps during a
storm.

## Fixture comparison (illustrative only)

Network: `graph_with_empty_roads()`. Storm: 25 mm in one hour. Budget: 40 cost
units. Costs are assumed test values, not real prices.

| Strategy | Plan | Cost | Service loss |
|----------|------|------|--------------|
| Optimum | `clear_d3` | 40 | 0 |
| Cheapest first | `clear_d1`, `harden_p1` | 30 | 8 |
| Highest direct risk first | `clear_d1`, `harden_p1` | 30 | 8 |

All numbers come from the test fixture. They show how the rules behave on one
small example. They are not measured Bengaluru infrastructure benefits.
