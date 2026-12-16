# Demo script: RetrofitIQ

Target length: 5 minutes. Use the test network from
`simulation-engine/tests/network_fixture.py` until real data arrives.
All costs are illustrative test values, not real prices.

## 1. Opening (30 seconds)

"This is RetrofitIQ. It shows which roads and services a storm will cut off,
and which upgrades give the most protection for a fixed budget."

## 2. The network (45 seconds)

Show the layered network from the fixture:

- Drains D1, D2 and D3 form a chain. Water flows D1 -> D2 -> D3.
- Road R1 is the entry. R2 leads to R3 (clinic) and R4 (hospital).
- Power substation P1 feeds the pump at D1 and both facilities.
- The hospital has priority 10. The clinic has priority 8.

State the storm: 25 mm of rain in one hour.

## 3. The cascade (60 seconds)

Run the four steps and show each result:

1. **Baseline:** no storm effect. Service loss is 0.
2. **Direct stress:** D1 is overloaded and spills 17 m3. R1 stays open,
   because the road threshold is 30 m3.
3. **Cascade:** no road is blocked in the healthy network. With the
   `graph_with_empty_roads` variant, D3 spills onto R3 and closes it.
4. **Service impact:** only the clinic is cut off. Service loss is 8.

Show the power-failure variant too: P1 fails, the pump at D1 stops, and
both facilities lose power. Service loss is 18.

## 4. Choosing upgrades (90 seconds)

Show three candidate upgrades and a budget of 40:

| Upgrade    | Cost | Target | Effect on this variant      |
|------------|------|--------|-----------------------------|
| clear_d1   | 10   | D1     | none, loss stays 8          |
| harden_p1  | 20   | P1     | none, loss stays 8          |
| clear_d3   | 40   | D3     | clinic restored, loss falls to 0 |

Run `compare_strategies` on the empty-roads variant:

- **All combinations (optimum):** picks `clear_d3`. Cost 40. Loss falls
  from 8 to 0.
- **Cheapest first:** picks `clear_d1` then `harden_p1`. Cost 30. Loss stays 8.
- **Highest direct risk first:** picks `clear_d1` then `harden_p1`. Cost 30.
  Loss stays 8.

Say: "Before any upgrade, the clinic is cut off and loss is 8. The cheapest
rules spend 30 on upgrades that do not restore it. The full search spends 40
on the one upgrade that brings the loss to 0. This is a fixture result, not a
measured city result."

## 5. Close (30 seconds)

"We test every affordable combination, so the plan is not a guess. The same
interface takes the corridor graph and upgrade list when they arrive."

## Demo commands

Run from `simulation-engine/`:

```bash
python -m pytest tests/test_optimiser.py
```

The tests use the fixture graphs and a 25 mm storm. They check the optimum,
budget limits, cost changes, tie cases, the two greedy comparisons and input
validation.
