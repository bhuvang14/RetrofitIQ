# RetrofitIQ architecture

```mermaid
flowchart TD
    subgraph Input["Input layer"]
        A[Corridor graph<br/>drainage, road, power, critical services]
        H[Hazard input<br/>rain depth, duration]
        U[Upgrade candidates<br/>name, cost, target nodes]
    end

    subgraph Sim["Simulation engine (unchanged)"]
        B[network_from_graph<br/>hazard_model.py]
        C[route_drainage<br/>hazard_model.py]
        D[cascade_engine.evaluate<br/>T0 baseline -> T1 direct stress<br/>-> T2 cascade -> T3 service impact]
        S[cascade_scores<br/>direct risk per asset]
    end

    subgraph Opt["Adaptation optimiser (adaptation_sim.py)"]
        V[Validate catalogue<br/>unique names, non-negative cost,<br/>known and unique targets]
        F[optimise_upgrades<br/>test every combination within budget]
        G[compare_strategies]
        CF[cheapest_first<br/>ascending cost]
        HR[highest_direct_risk_first<br/>descending direct risk]
    end

    A --> B --> C --> D
    H --> C
    U --> V --> F
    U --> CF
    U --> HR
    S --> HR
    F --> D
    CF --> D
    HR --> D
    F --> G
    CF --> G
    HR --> G
    G --> O[Optimum plan<br/>least service loss, then lower cost]
    G --> P1[Cheapest-first plan]
    G --> P2[Highest-direct-risk-first plan]
    O --> R[API response / demo]
    P1 --> R
    P2 --> R

    subgraph Pending["Planned integration (not yet merged)"]
        GEO[geospatial/<br/>graph loader]
        UPG[upgrades.json<br/>candidate list]
    end
    GEO -.-> A
    UPG -.-> U
```

## Layers

1. **Input layer:** the layered corridor graph, the storm hazard and the
   upgrade candidates. The test fixture (`tests/network_fixture.py`) stands in
   until `geospatial/` and `upgrades.json` are available.
2. **Hazard model:** deterministic rainfall-runoff and drainage routing. It
   produces drain states, overflow volumes and blocked roads.
3. **Cascade engine:** `evaluate(network, hazard, upgrades)` runs four steps:
   `t0_baseline`, `t1_direct_stress`, `t2_cascade`, `t3_service_impact`.
   Service loss is the sum of the priority weights of lost facilities.
4. **Adaptation optimiser:** `adaptation_sim.py` copies the graph, sets the
   `upgrade` attribute on target nodes, and calls `evaluate` for each
   affordable combination. It also runs two greedy rules for comparison.
5. **Output layer:** plan comparison for the API and the pitch.

## Data contract

| Item          | Source now                                   | Planned source        |
|---------------|----------------------------------------------|-----------------------|
| Network graph | `tests/network_fixture.py` (temporary)       | `geospatial/` loader  |
| Hazard        | `hazard_model.Hazard`                        | API request           |
| Upgrade list  | `adaptation_sim.Upgrade`                     | `upgrades.json`       |
| Plan result   | `adaptation_sim.PlanResult`                  | API response          |
