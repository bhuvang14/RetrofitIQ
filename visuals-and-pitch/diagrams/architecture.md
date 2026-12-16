# RetrofitIQ architecture

```mermaid
flowchart TD
    A[Network data<br/>drainage, road, power, critical services] --> B[network_from_graph<br/>hazard_model.py]
    H[Hazard input<br/>rain depth, duration] --> C[route_drainage<br/>hazard_model.py]
    B --> C
    C --> D[cascade_engine.evaluate<br/>T0 baseline -> T1 direct stress<br/>-> T2 cascade -> T3 service impact]
    D --> E[Service loss<br/>sum of lost priority weights]
    U[Upgrade candidates<br/>name, cost, targets] --> F[adaptation_sim.optimise_upgrades<br/>tests every combination within budget]
    F --> D
    F --> G[compare_strategies]
    G --> I[Optimum plan]
    G --> J[Cheapest first plan]
    G --> K[Highest direct risk first plan]
    J --> L[cascade_scores<br/>direct risk per asset]
    K --> L
    E --> M[Demo / pitch]
    I --> M
    J --> M
    K --> M
```

## Layers

1. **Input layer:** graph and hazard data. The test fixture
   (`tests/network_fixture.py`) stands in for real corridor data.
2. **Hazard model:** deterministic rainfall-runoff and drainage routing. It
   produces drain states, overflow volumes and blocked roads.
3. **Cascade engine:** `evaluate(network, hazard, upgrades)` runs four steps:
   `t0_baseline`, `t1_direct_stress`, `t2_cascade`, `t3_service_impact`.
   Service loss is the sum of the priority weights of lost facilities.
4. **Adaptation optimiser:** `adaptation_sim.py` copies the graph, tags
   upgrade targets, and calls `evaluate` for each affordable combination.
   It returns the plan with the least service loss. It also runs two greedy
   rules for comparison: cheapest first, and highest direct risk first.
5. **Output layer:** plan comparison for the demo and pitch.

## Data contract

| Item          | Source                                  |
|---------------|-----------------------------------------|
| Network graph | `tests/network_fixture.py` (temporary)  |
| Hazard        | `hazard_model.Hazard`                   |
| Upgrade cost  | `adaptation_sim.Upgrade`                |
| Plan result   | `adaptation_sim.PlanResult`             |
