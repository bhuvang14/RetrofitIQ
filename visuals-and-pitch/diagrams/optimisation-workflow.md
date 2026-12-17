# Optimisation workflow

```mermaid
flowchart TD
    Start([Input: graph, hazard,<br/>upgrades, budget]) --> Check{Budget >= 0 and<br/>catalogue valid?}
    Check -- No --> Err[Raise ValueError]
    Check -- Yes --> Split

    subgraph Full["Exhaustive search (optimise_upgrades)"]
        Split --> Enum[Enumerate every subset<br/>of the upgrade list]
        Enum --> Fit{Total cost <= budget?}
        Fit -- No --> Skip[Drop subset]
        Fit -- Yes --> Eval[Copy graph, tag target nodes,<br/>call evaluate]
        Eval --> Key[Score = service loss,<br/>cost, sorted names]
        Key --> Min[Keep the lowest score]
    end

    subgraph Cheap["Greedy comparison (cheapest_first)"]
        Split --> SortC[Sort by cost, then name]
        SortC --> FillC[Add each upgrade<br/>if it fits the budget]
        FillC --> EvalC[Evaluate chosen plan]
    end

    subgraph Risk["Greedy comparison (highest_direct_risk_first)"]
        Split --> Score[Direct risk =<br/>sum of cascade_scores for targets]
        Score --> SortR[Sort by risk descending,<br/>then cost, then name]
        SortR --> FillR[Add each upgrade<br/>if it fits the budget]
        FillR --> EvalR[Evaluate chosen plan]
    end

    Min --> Out[compare_strategies:<br/>optimum, cheapest first,<br/>highest direct risk first]
    EvalC --> Out
    EvalR --> Out
```

## Notes

- Above 12 upgrades the exhaustive search is replaced by a greedy one (ADR-013), which may not find the best plan.

- The empty subset always fits a non-negative budget, so a plan exists even when
  no upgrade is affordable.
- The exhaustive search tests at most `2^N` subsets for `N` upgrades.
- Both greedy rules make one pass and never remove a chosen upgrade. If an
  upgrade does not fit the remaining budget, the rule skips it.
- Tie rule for all plans: lower service loss, then lower total cost, then
  lexicographic order of the sorted upgrade names.
