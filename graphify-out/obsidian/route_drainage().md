---
source_file: "simulation-engine/src/hazard_model.py"
type: "code"
community: "Hazard Model Core"
location: "L322"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Hazard_Model_Core
---

# route_drainage()

## Connections
- [[dot-as_dict()_1]] - `calls` [INFERRED]
- [[dot-resolved_intensity()]] - `calls` [INFERRED]
- [[DrainResult]] - `calls` [EXTRACTED]
- [[Hazard]] - `references` [EXTRACTED]
- [[HazardResult]] - `calls` [EXTRACTED]
- [[Network]] - `references` [EXTRACTED]
- [[Route the storm through the drainage chain, upstream to downstream. Args…]] - `rationale_for` [EXTRACTED]
- [[_effective_capacity()]] - `calls` [EXTRACTED]
- [[_is_protected()]] - `calls` [EXTRACTED]
- [[_step_t1()]] - `calls` [EXTRACTED]
- [[failed_drains_from_graph()]] - `calls` [EXTRACTED]
- [[hazard_model.py]] - `contains` [EXTRACTED]
- [[peak_flow_m3s()]] - `calls` [EXTRACTED]
- [[runoff_volume_m3()]] - `calls` [EXTRACTED]
- [[test_capacity_limited_drain_reports_the_unrouted_remainder()]] - `calls` [EXTRACTED]
- [[test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic()]] - `calls` [EXTRACTED]
- [[test_catchment_inflow_equals_total_runoff_on_a_single_chained_system()]] - `calls` [EXTRACTED]
- [[test_drain_passes_capacity_and_stores_the_rest()]] - `calls` [EXTRACTED]
- [[test_hazard_model.py]] - `imports` [EXTRACTED]
- [[test_longer_storm_routes_a_larger_capacity_volume()]] - `calls` [EXTRACTED]
- [[test_mass_balance.py]] - `imports` [EXTRACTED]
- [[test_mass_balance_holds_for_every_drain()]] - `calls` [EXTRACTED]
- [[test_mass_balance_holds_for_the_whole_catchment()]] - `calls` [EXTRACTED]
- [[test_mass_balance_on_a_standalone_drain()]] - `calls` [EXTRACTED]
- [[test_mass_balance_with_a_collapsed_drain()]] - `calls` [EXTRACTED]
- [[test_network_and_hazard_are_not_mutated_by_routing()]] - `calls` [EXTRACTED]
- [[test_nothing_is_created_or_destroyed_when_the_outlet_is_closed()]] - `calls` [EXTRACTED]
- [[test_outlet_passes_the_surplus_out_of_the_system()]] - `calls` [EXTRACTED]
- [[test_passed_flow_enters_the_next_drain()]] - `calls` [EXTRACTED]
- [[test_pump_drain_capacity_is_boosted_while_powered()]] - `calls` [EXTRACTED]
- [[test_repeatability.py]] - `imports` [EXTRACTED]
- [[test_road_blocking_uses_the_config_overflow_threshold()]] - `calls` [EXTRACTED]
- [[test_routing_is_repeatable()]] - `calls` [EXTRACTED]
- [[test_storage_limit_is_never_exceeded()]] - `calls` [EXTRACTED]
- [[test_zero_capacity_drain_overflows_everything()]] - `calls` [EXTRACTED]
- [[topological_drain_order()]] - `calls` [EXTRACTED]
- [[utilised_state()]] - `calls` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Hazard_Model_Core