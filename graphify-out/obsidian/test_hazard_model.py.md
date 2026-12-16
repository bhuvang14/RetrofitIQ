---
source_file: "simulation-engine/tests/test_hazard_model.py"
type: "code"
community: "Hazard Model Core"
location: "L1"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Hazard_Model_Core
---

# test_hazard_model.py

## Connections
- [[Drain]] - `imports` [EXTRACTED]
- [[Hazard]] - `imports` [EXTRACTED]
- [[Network]] - `imports` [EXTRACTED]
- [[Unit tests for the rainfall-runoff formulas and the routing primitives.]] - `rationale_for` [EXTRACTED]
- [[base_graph()]] - `imports` [EXTRACTED]
- [[config.py]] - `imports_from` [EXTRACTED]
- [[hazard_model.py]] - `imports_from` [EXTRACTED]
- [[math]] - `imports` [EXTRACTED]
- [[network_fixture.py]] - `imports_from` [EXTRACTED]
- [[peak_flow_m3s()]] - `imports` [EXTRACTED]
- [[pytest]] - `imports` [EXTRACTED]
- [[route_drainage()]] - `imports` [EXTRACTED]
- [[runoff_volume_m3()]] - `imports` [EXTRACTED]
- [[src__init__.py]] - `imports_from` [EXTRACTED]
- [[test_adapter_accepts_a_road_link_declared_in_either_direction()]] - `contains` [EXTRACTED]
- [[test_adapter_defaults_capacity_and_storage_when_absent()]] - `contains` [EXTRACTED]
- [[test_adapter_reads_the_layers_and_the_chain()]] - `contains` [EXTRACTED]
- [[test_capacity_limited_drain_reports_the_unrouted_remainder()]] - `contains` [EXTRACTED]
- [[test_default_capacity_constants_are_the_assumed_ones()]] - `contains` [EXTRACTED]
- [[test_drain_passes_capacity_and_stores_the_rest()]] - `contains` [EXTRACTED]
- [[test_explicit_intensity_overrides_depth_derived_intensity()]] - `contains` [EXTRACTED]
- [[test_hazard_derives_intensity_from_depth_and_duration()]] - `contains` [EXTRACTED]
- [[test_hazard_dict_exposes_resolved_values()]] - `contains` [EXTRACTED]
- [[test_invalid_duration_is_rejected()]] - `contains` [EXTRACTED]
- [[test_longer_storm_routes_a_larger_capacity_volume()]] - `contains` [EXTRACTED]
- [[test_network_and_hazard_are_not_mutated_by_routing()]] - `contains` [EXTRACTED]
- [[test_only_three_asset_states_exist()]] - `contains` [EXTRACTED]
- [[test_peak_flow_formula_matches_hand_calculation()]] - `contains` [EXTRACTED]
- [[test_pump_drain_capacity_is_boosted_while_powered()]] - `contains` [EXTRACTED]
- [[test_road_blocking_uses_the_config_overflow_threshold()]] - `contains` [EXTRACTED]
- [[test_runoff_volume_formula_matches_hand_calculation()]] - `contains` [EXTRACTED]
- [[test_upstream_to_downstream_order_is_resolved_from_pointers()]] - `contains` [EXTRACTED]
- [[test_utilisation_maps_to_exactly_one_state()]] - `contains` [EXTRACTED]
- [[test_zero_area_produces_zero_flow_and_volume()]] - `contains` [EXTRACTED]
- [[test_zero_capacity_drain_overflows_everything()]] - `contains` [EXTRACTED]
- [[test_zero_coefficient_produces_no_runoff()]] - `contains` [EXTRACTED]
- [[topological_drain_order()]] - `imports` [EXTRACTED]
- [[utilised_state()]] - `imports` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Hazard_Model_Core