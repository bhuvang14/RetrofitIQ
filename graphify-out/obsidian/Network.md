---
source_file: "simulation-engine/src/hazard_model.py"
type: "code"
community: "Hazard Model Core"
location: "L202"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Hazard_Model_Core
---

# Network

## Connections
- [[Hand-built layers plus the static catalogue needed for routing.]] - `rationale_for` [EXTRACTED]
- [[_center_of()]] - `uses` [INFERRED]
- [[_facility_drain()]] - `uses` [INFERRED]
- [[_facility_power()]] - `uses` [INFERRED]
- [[_failure_blocked_roads()]] - `uses` [INFERRED]
- [[_heat_capacity_overrides()]] - `uses` [INFERRED]
- [[_is_protected()]] - `references` [EXTRACTED]
- [[_is_upgraded_power()]] - `uses` [INFERRED]
- [[_resolve_network()]] - `uses` [INFERRED]
- [[_run_steps()]] - `uses` [INFERRED]
- [[_step_t0()]] - `uses` [INFERRED]
- [[_step_t1()]] - `uses` [INFERRED]
- [[_step_t2()]] - `uses` [INFERRED]
- [[_step_t3()]] - `uses` [INFERRED]
- [[blocked_roads()]] - `references` [EXTRACTED]
- [[cascade_engine.py]] - `imports` [EXTRACTED]
- [[failed_drains_from_graph()]] - `references` [EXTRACTED]
- [[failed_power_nodes()]] - `references` [EXTRACTED]
- [[hazard_model.py]] - `contains` [EXTRACTED]
- [[network_from_graph()]] - `calls` [EXTRACTED]
- [[power_nodes_in_use()]] - `references` [EXTRACTED]
- [[power_states()]] - `references` [EXTRACTED]
- [[power_states_with_offline_voltage()]] - `uses` [INFERRED]
- [[road_overflow_volume()]] - `references` [EXTRACTED]
- [[route_drainage()]] - `references` [EXTRACTED]
- [[test_capacity_limited_drain_reports_the_unrouted_remainder()]] - `calls` [EXTRACTED]
- [[test_drain_passes_capacity_and_stores_the_rest()]] - `calls` [EXTRACTED]
- [[test_hazard_model.py]] - `imports` [EXTRACTED]
- [[test_longer_storm_routes_a_larger_capacity_volume()]] - `calls` [EXTRACTED]
- [[test_mass_balance.py]] - `imports` [EXTRACTED]
- [[test_mass_balance_on_a_standalone_drain()]] - `calls` [EXTRACTED]
- [[test_network_and_hazard_are_not_mutated_by_routing()]] - `calls` [EXTRACTED]
- [[test_pump_drain_capacity_is_boosted_while_powered()]] - `calls` [EXTRACTED]
- [[test_upstream_to_downstream_order_is_resolved_from_pointers()]] - `calls` [EXTRACTED]
- [[test_zero_capacity_drain_overflows_everything()]] - `calls` [EXTRACTED]
- [[topological_drain_order()]] - `references` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Hazard_Model_Core