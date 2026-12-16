# Sensitivity testing notes

All checks below use the fixture graphs in `simulation-engine/tests/`.
No real corridor data or real prices are used.

## Cases covered in `tests/test_optimiser.py`

| Case | What changes | Expected result on `graph_with_empty_roads` (loss 8 without action) |
|------|--------------|----------------------------------------------------------------------|
| Budget sweep | Budget 0, 9.99, 10, 29.99, 30, 39.99, 40, 100 | Below 40 no affordable upgrade cuts the loss, so the empty plan wins (cost 0, loss 8). At 40 or more, `clear_d3` wins (cost 40, loss 0). Cost never exceeds budget. |
| Higher cost | `clear_d3` costs 60, budget 40 | Empty plan, loss 8. |
| Lower cost | `clear_d3` costs 15, budget 15 | `clear_d3` wins over cheaper `clear_d1`, loss 0. |
| No affordable upgrade | Budget 0 | Empty plan, cost 0, loss 8. |
| Multi-target upgrade | `fix_chain` targets D1 and D3 for 25 | Both nodes are tagged; loss 0. |
| Road protection | `protect_r3` targets R3 for 25 | Loss 0, because R3 stays open. |
| Equal loss, lower cost | `protect_r3` 30 vs `clear_d3` 35 | `protect_r3` wins (loss 0, cost 30). |
| Equal loss, equal cost | `clear_d3` 35 vs `protect_r3` 35 | `clear_d3` wins by name order. |

## Assumptions

- Upgrade costs are abstract test numbers, not rupee estimates.
- The storm is 25 mm over one hour, as in `network_fixture.py`.
- An upgrade makes its target node protected from failure; it does not model
  partial capacity changes.
- Direct risk uses `cascade_scores`, which is measured with no rain.

## Limitations

- Exhaustive search tests up to `2^N` subsets. A large real `upgrades.json` will
  need a cap on candidates or a pruning rule.
- The optimiser assumes one upgrade per target node.
- Greedy rules make one pass and do not reconsider earlier choices.
- The fixture shows how the rules behave. It does not prove real infrastructure
  benefits or savings.
