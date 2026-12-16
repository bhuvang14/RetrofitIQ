---
source_file: "simulation-engine/src/cascade_engine.py"
type: "code"
community: "Cascade Evaluation & Fixtures"
location: "L630"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Cascade_Evaluation__Fixtures
---

# evaluate()

## Connections
- [[dot-as_dict()_1]] - `calls` [INFERRED]
- [[Any_2]] - `references` [EXTRACTED]
- [[CascadeResult]] - `calls` [EXTRACTED]
- [[Hazard]] - `uses` [INFERRED]
- [[Run the full cascade and return the result. No side effects. ``upgrades`` is a…]] - `rationale_for` [EXTRACTED]
- [[_baseline_risk()]] - `calls` [EXTRACTED]
- [[_default_entry()]] - `calls` [EXTRACTED]
- [[_direct_service_loss()]] - `calls` [EXTRACTED]
- [[_evaluate_plan()]] - `calls` [EXTRACTED]
- [[_heat_result()]] - `calls` [EXTRACTED]
- [[_layer_nodes()]] - `calls` [EXTRACTED]
- [[_resolve_network()]] - `calls` [EXTRACTED]
- [[_run_steps()]] - `calls` [EXTRACTED]
- [[adaptation_sim.py]] - `imports` [EXTRACTED]
- [[cascade_engine.py]] - `contains` [EXTRACTED]
- [[facility_priority()]] - `calls` [EXTRACTED]
- [[test_asset_states_are_always_one_of_three()]] - `calls` [EXTRACTED]
- [[test_baseline_outage_is_counted_without_any_storm()]] - `calls` [EXTRACTED]
- [[test_blocking_the_hospital_spur_reaches_the_hospital_too()]] - `calls` [EXTRACTED]
- [[test_cascade_engine.py]] - `imports` [EXTRACTED]
- [[test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic()]] - `calls` [EXTRACTED]
- [[test_cascade_reachability_is_computed_from_the_entry_node()]] - `calls` [EXTRACTED]
- [[test_clinic_spur_blocks_alone_and_a_d3_upgrade_restores_service()]] - `calls` [EXTRACTED]
- [[test_direct_stress_classifies_every_asset()]] - `calls` [EXTRACTED]
- [[test_evaluate_does_not_mutate_a_prebuilt_network()]] - `calls` [EXTRACTED]
- [[test_evaluate_does_not_mutate_the_hazard_or_the_upgrade_set()]] - `calls` [EXTRACTED]
- [[test_evaluate_does_not_mutate_the_input_graph()]] - `calls` [EXTRACTED]
- [[test_evaluate_is_repeatable_across_freshly_built_graphs()]] - `calls` [EXTRACTED]
- [[test_evaluate_is_repeatable_for_the_same_graph_object()]] - `calls` [EXTRACTED]
- [[test_evaluate_rejects_a_bad_hazard()]] - `calls` [EXTRACTED]
- [[test_evaluate_rejects_a_bad_network()]] - `calls` [EXTRACTED]
- [[test_facility_depends_on_its_power_node_only()]] - `calls` [EXTRACTED]
- [[test_healthy_network_baseline_loses_nothing()]] - `calls` [EXTRACTED]
- [[test_identical_inputs_give_identical_numbers_not_just_identical_labels()]] - `calls` [EXTRACTED]
- [[test_lost_facilities_are_reported_with_reasons()]] - `calls` [EXTRACTED]
- [[test_multi_graphs_are_rejected_on_the_rainfall_path_too()]] - `calls` [EXTRACTED]
- [[test_no_entry_flag_falls_back_to_the_leftmost_road_node()]] - `calls` [EXTRACTED]
- [[test_no_probability_fields_are_produced()]] - `calls` [EXTRACTED]
- [[test_over_capacity_facility_is_lost_even_when_reachable()]] - `calls` [EXTRACTED]
- [[test_power_failure_reaches_both_facilities_through_the_pump()]] - `calls` [EXTRACTED]
- [[test_rain_metadata_on_the_rainfall_path_is_untouched()]] - `calls` [EXTRACTED]
- [[test_removing_the_blockage_restores_service()]] - `calls` [EXTRACTED]
- [[test_repeatability.py]] - `imports` [EXTRACTED]
- [[test_repeatability_across_scenarios()]] - `calls` [EXTRACTED]
- [[test_result_contains_every_step()]] - `calls` [EXTRACTED]
- [[test_routing_is_upstream_to_downstream()]] - `calls` [EXTRACTED]
- [[test_service_loss_is_the_sum_of_priority_weights()]] - `calls` [EXTRACTED]
- [[test_step_order_does_not_leak_state_between_calls()]] - `calls` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Cascade_Evaluation__Fixtures