# Sensitivity testing notes

> These notes cover the optimiser unit tests on a test fixture. The app's sensitivity check on real datasets is the "Run sensitivity check" button on the Impact report screen.

Tests in `simulation-engine/tests/test_optimiser.py` cover:

- Budgets from 0 to 100: no plan exceeds the budget, and `clear_d3` is chosen
  only when it fits (cost 40).
- Cost changes: raising `clear_d3` to 60 makes it unaffordable; lowering it to
  15 lets it beat the cheaper ineffective `clear_d1`.
- No affordable upgrade: a budget of 0 returns the empty plan.
- Different upgrades: a multi-target upgrade on D1 and D3, and a road
  protection on R3, both restore service.
- Equal service loss: the lower-cost plan wins, then the name order.
- A power upgrade restores both facilities on the power-failure graph.

## Assumptions

- Upgrade costs are abstract test numbers, not rupee estimates.
- The storm is 25 mm over one hour.
- An upgrade protects its target node from failure. It does not model partial
  capacity changes.
- Direct risk uses `cascade_scores`, which is measured with no rain.

## Limitations

- Exhaustive search tests up to `2^N` subsets. A large real `upgrades.json` will
  need a cap on candidates or a pruning rule.
- Each node may be targeted by only one upgrade.
- Greedy rules make one pass and never remove an earlier choice.
- Fixture results show rule behaviour only. They do not prove real
  infrastructure benefits.
