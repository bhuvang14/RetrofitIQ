---
source_file: "simulation-engine/src/hazard_model.py"
type: "code"
community: "Hazard Model Core"
location: "L44"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Hazard_Model_Core
---

# Hazard

## Connections
- [[dot-as_dict()_1]] - `method` [EXTRACTED]
- [[dot-peak_flow()]] - `method` [EXTRACTED]
- [[dot-resolved_intensity()]] - `method` [EXTRACTED]
- [[dot-runoff_volume()]] - `method` [EXTRACTED]
- [[A rainfall event plus the catchment it falls on. ``rain_depth_mm`` alone is…]] - `rationale_for` [EXTRACTED]
- [[_run_steps()]] - `uses` [INFERRED]
- [[_step_t0()]] - `uses` [INFERRED]
- [[_step_t1()]] - `uses` [INFERRED]
- [[_step_t2()]] - `uses` [INFERRED]
- [[_step_t3()]] - `uses` [INFERRED]
- [[cascade_engine.py]] - `imports` [EXTRACTED]
- [[cascade_scores()]] - `calls` [EXTRACTED]
- [[evaluate()]] - `uses` [INFERRED]
- [[evaluate_heat()]] - `calls` [EXTRACTED]
- [[failed_drains_from_graph()]] - `references` [EXTRACTED]
- [[hazard_model.py]] - `contains` [EXTRACTED]
- [[route_drainage()]] - `references` [EXTRACTED]
- [[test_baseline_outage_is_counted_without_any_storm()]] - `calls` [EXTRACTED]
- [[test_blocking_the_hospital_spur_reaches_the_hospital_too()]] - `calls` [EXTRACTED]
- [[test_capacity_limited_drain_reports_the_unrouted_remainder()]] - `calls` [EXTRACTED]
- [[test_cascade_engine.py]] - `imports` [EXTRACTED]
- [[test_catchment_inflow_equals_total_runoff_on_a_single_chained_system()]] - `calls` [EXTRACTED]
- [[test_drain_passes_capacity_and_stores_the_rest()]] - `calls` [EXTRACTED]
- [[test_evaluate_does_not_mutate_the_hazard_or_the_upgrade_set()]] - `calls` [EXTRACTED]
- [[test_explicit_intensity_overrides_depth_derived_intensity()]] - `calls` [EXTRACTED]
- [[test_hazard_derives_intensity_from_depth_and_duration()]] - `calls` [EXTRACTED]
- [[test_hazard_dict_exposes_resolved_values()]] - `calls` [EXTRACTED]
- [[test_hazard_model.py]] - `imports` [EXTRACTED]
- [[test_invalid_duration_is_rejected()]] - `calls` [EXTRACTED]
- [[test_longer_storm_routes_a_larger_capacity_volume()]] - `calls` [EXTRACTED]
- [[test_mass_balance.py]] - `imports` [EXTRACTED]
- [[test_mass_balance_on_a_standalone_drain()]] - `calls` [EXTRACTED]
- [[test_mass_balance_with_a_collapsed_drain()]] - `calls` [EXTRACTED]
- [[test_multi_graphs_are_rejected_on_the_rainfall_path_too()]] - `calls` [EXTRACTED]
- [[test_network_and_hazard_are_not_mutated_by_routing()]] - `calls` [EXTRACTED]
- [[test_nothing_is_created_or_destroyed_when_the_outlet_is_closed()]] - `calls` [EXTRACTED]
- [[test_outlet_passes_the_surplus_out_of_the_system()]] - `calls` [EXTRACTED]
- [[test_passed_flow_enters_the_next_drain()]] - `calls` [EXTRACTED]
- [[test_pump_drain_capacity_is_boosted_while_powered()]] - `calls` [EXTRACTED]
- [[test_rain_metadata_on_the_rainfall_path_is_untouched()]] - `calls` [EXTRACTED]
- [[test_repeatability.py]] - `imports` [EXTRACTED]
- [[test_road_blocking_uses_the_config_overflow_threshold()]] - `calls` [EXTRACTED]
- [[test_zero_capacity_drain_overflows_everything()]] - `calls` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Hazard_Model_Core