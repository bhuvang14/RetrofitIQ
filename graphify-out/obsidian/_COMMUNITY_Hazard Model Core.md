---
type: community
members: 99
---

# Hazard Model Core

**Members:** 99 nodes

## Members
- [[dot-as_dict()]] - code - simulation-engine/src/hazard_model.py
- [[dot-as_dict()_1]] - code - simulation-engine/src/hazard_model.py
- [[dot-as_dict()_2]] - code - simulation-engine/src/hazard_model.py
- [[dot-failed_drains()]] - code - simulation-engine/src/hazard_model.py
- [[dot-mass_balance_residual()]] - code - simulation-engine/src/hazard_model.py
- [[dot-overflow_by_drain()]] - code - simulation-engine/src/hazard_model.py
- [[dot-peak_flow()]] - code - simulation-engine/src/hazard_model.py
- [[dot-resolved_intensity()]] - code - simulation-engine/src/hazard_model.py
- [[dot-runoff_volume()]] - code - simulation-engine/src/hazard_model.py
- [[A drain that receives more than it can convey stores, then overflows.]] - rationale - simulation-engine/tests/test_hazard_model.py
- [[A failed drain routes everything to overflow instead of leaking it.]] - rationale - simulation-engine/tests/test_mass_balance.py
- [[A powered pump raises conveyance; a dead pump cannot pass anything.]] - rationale - simulation-engine/tests/test_hazard_model.py
- [[A rainfall event plus the catchment it falls on. ``rain_depth_mm`` alone is…]] - rationale - simulation-engine/src/hazard_model.py
- [[Any]] - code
- [[Build the routing catalogue from a layered networkx graph. Drainage nodes carry…]] - rationale - simulation-engine/src/hazard_model.py
- [[Closing the outlet can only shift water into storage or overflow.]] - rationale - simulation-engine/tests/test_mass_balance.py
- [[Constant rainfall intensity in mmh.]] - rationale - simulation-engine/src/hazard_model.py
- [[Convenience wrapper used by the cascade engine for sensitivity runs.]] - rationale - simulation-engine/src/hazard_model.py
- [[Conveyance capacity of a drain once pumping and upgrades are applied.]] - rationale - simulation-engine/src/hazard_model.py
- [[D1 is the only drain with a catchment, so total inflow == its own runoff.]] - rationale - simulation-engine/tests/test_mass_balance.py
- [[Deterministic rainfall-runoff and drainage-routing model. The model is…]] - rationale - simulation-engine/src/hazard_model.py
- [[Deterministic routing result for a single drain node.]] - rationale - simulation-engine/src/hazard_model.py
- [[Downstream inflow is exactly the upstream passed volume.]] - rationale - simulation-engine/tests/test_mass_balance.py
- [[Drain]] - code - simulation-engine/src/hazard_model.py
- [[DrainResult]] - code - simulation-engine/src/hazard_model.py
- [[Hand-built layers plus the static catalogue needed for routing.]] - rationale - simulation-engine/src/hazard_model.py
- [[Hazard]] - code - simulation-engine/src/hazard_model.py
- [[HazardResult]] - code - simulation-engine/src/hazard_model.py
- [[Map a loadcapacity ratio onto one of the three deterministic states.]] - rationale - simulation-engine/src/hazard_model.py
- [[Mass-balance tests every drain must conserve water exactly. For each drain…]] - rationale - simulation-engine/tests/test_mass_balance.py
- [[Network]] - code - simulation-engine/src/hazard_model.py
- [[One drainage node in the routing chain.]] - rationale - simulation-engine/src/hazard_model.py
- [[Overflow volume of the drain linked to a road, in m3. A road is fed by exactly…]] - rationale - simulation-engine/src/hazard_model.py
- [[Peak flow Q in m3s for the whole catchment.]] - rationale - simulation-engine/src/hazard_model.py
- [[Peak flow in m3s ``0.00278  C  i  A`` with i in mmh and A in ha.]] - rationale - simulation-engine/src/hazard_model.py
- [[Power nodes that at least one pump or critical service depends on.]] - rationale - simulation-engine/src/hazard_model.py
- [[Rainfall summary plus the routed drainage result.]] - rationale - simulation-engine/src/hazard_model.py
- [[Roads whose linked drain spills more than the overflow threshold. An upgraded…]] - rationale - simulation-engine/src/hazard_model.py
- [[Route the storm through the drainage chain, upstream to downstream. Args…]] - rationale - simulation-engine/src/hazard_model.py
- [[Runoff volume V in m3 for the whole catchment.]] - rationale - simulation-engine/src/hazard_model.py
- [[Runoff volume in m3 ``C  rain_depth_mm  A  10``.]] - rationale - simulation-engine/src/hazard_model.py
- [[State per power node. A substation fails deterministically when the load it…]] - rationale - simulation-engine/src/hazard_model.py
- [[Unit tests for the rainfall-runoff formulas and the routing primitives.]] - rationale - simulation-engine/tests/test_hazard_model.py
- [[Upstream-to-downstream order of the drainage chain. Deterministic falls back…]] - rationale - simulation-engine/src/hazard_model.py
- [[_effective_capacity()]] - code - simulation-engine/src/hazard_model.py
- [[_is_drain()]] - code - simulation-engine/src/hazard_model.py
- [[_is_power()]] - code - simulation-engine/src/hazard_model.py
- [[_is_protected()]] - code - simulation-engine/src/hazard_model.py
- [[_is_road()]] - code - simulation-engine/src/hazard_model.py
- [[``inflow - (passed + stored + overflow)``; zero when balanced.]] - rationale - simulation-engine/src/hazard_model.py
- [[blocked_roads()]] - code - simulation-engine/src/hazard_model.py
- [[failed_drains_from_graph()]] - code - simulation-engine/src/hazard_model.py
- [[failed_power_nodes()]] - code - simulation-engine/src/hazard_model.py
- [[hazard_model.py]] - code - simulation-engine/src/hazard_model.py
- [[network_from_graph()]] - code - simulation-engine/src/hazard_model.py
- [[parametrize]] - code
- [[parametrize_1]] - code
- [[peak_flow_m3s()]] - code - simulation-engine/src/hazard_model.py
- [[power_nodes_in_use()]] - code - simulation-engine/src/hazard_model.py
- [[power_states()]] - code - simulation-engine/src/hazard_model.py
- [[pytest]] - concept
- [[road_overflow_volume()]] - code - simulation-engine/src/hazard_model.py
- [[route_drainage()]] - code - simulation-engine/src/hazard_model.py
- [[runoff_volume_m3()]] - code - simulation-engine/src/hazard_model.py
- [[test_adapter_accepts_a_road_link_declared_in_either_direction()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_adapter_defaults_capacity_and_storage_when_absent()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_adapter_reads_the_layers_and_the_chain()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_capacity_limited_drain_reports_the_unrouted_remainder()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_catchment_inflow_equals_total_runoff_on_a_single_chained_system()]] - code - simulation-engine/tests/test_mass_balance.py
- [[test_default_capacity_constants_are_the_assumed_ones()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_drain_passes_capacity_and_stores_the_rest()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_explicit_intensity_overrides_depth_derived_intensity()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_hazard_derives_intensity_from_depth_and_duration()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_hazard_dict_exposes_resolved_values()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_hazard_model.py]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_invalid_duration_is_rejected()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_longer_storm_routes_a_larger_capacity_volume()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_mass_balance.py]] - code - simulation-engine/tests/test_mass_balance.py
- [[test_mass_balance_holds_for_every_drain()]] - code - simulation-engine/tests/test_mass_balance.py
- [[test_mass_balance_holds_for_the_whole_catchment()]] - code - simulation-engine/tests/test_mass_balance.py
- [[test_mass_balance_on_a_standalone_drain()]] - code - simulation-engine/tests/test_mass_balance.py
- [[test_mass_balance_with_a_collapsed_drain()]] - code - simulation-engine/tests/test_mass_balance.py
- [[test_network_and_hazard_are_not_mutated_by_routing()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_nothing_is_created_or_destroyed_when_the_outlet_is_closed()]] - code - simulation-engine/tests/test_mass_balance.py
- [[test_only_three_asset_states_exist()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_outlet_passes_the_surplus_out_of_the_system()]] - code - simulation-engine/tests/test_mass_balance.py
- [[test_passed_flow_enters_the_next_drain()]] - code - simulation-engine/tests/test_mass_balance.py
- [[test_peak_flow_formula_matches_hand_calculation()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_pump_drain_capacity_is_boosted_while_powered()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_road_blocking_uses_the_config_overflow_threshold()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_runoff_volume_formula_matches_hand_calculation()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_storage_limit_is_never_exceeded()]] - code - simulation-engine/tests/test_mass_balance.py
- [[test_upstream_to_downstream_order_is_resolved_from_pointers()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_utilisation_maps_to_exactly_one_state()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_zero_area_produces_zero_flow_and_volume()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_zero_capacity_drain_overflows_everything()]] - code - simulation-engine/tests/test_hazard_model.py
- [[test_zero_coefficient_produces_no_runoff()]] - code - simulation-engine/tests/test_hazard_model.py
- [[topological_drain_order()]] - code - simulation-engine/src/hazard_model.py
- [[utilised_state()]] - code - simulation-engine/src/hazard_model.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Hazard_Model_Core
SORT file.name ASC
```

## Connections to other communities
- 54 edges to [[_COMMUNITY_Cascade Evaluation & Fixtures]]
- 32 edges to [[_COMMUNITY_Cascade Engine Internals]]
- 4 edges to [[_COMMUNITY_Geospatial Corridor Loader]]
- 3 edges to [[_COMMUNITY_Heat Derating & Tests]]
- 3 edges to [[_COMMUNITY_Heat Model Results]]
- 1 edge to [[_COMMUNITY_Heat Cascade Integration]]
- 1 edge to [[_COMMUNITY_Heat Sensitivity Rules]]
- 1 edge to [[_COMMUNITY_Backend Upgrade Optimiser]]
- 1 edge to [[_COMMUNITY_Backend API Tests]]

## Top bridge nodes
- [[hazard_model.py]] - degree 31, connects to 6 communities
- [[Hazard]] - degree 43, connects to 5 communities
- [[pytest]] - degree 40, connects to 3 communities
- [[test_hazard_model.py]] - degree 38, connects to 3 communities
- [[network_from_graph()]] - degree 26, connects to 3 communities