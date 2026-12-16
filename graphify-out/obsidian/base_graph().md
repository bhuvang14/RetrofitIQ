---
source_file: "simulation-engine/tests/network_fixture.py"
type: "code"
community: "Cascade Evaluation & Fixtures"
location: "L51"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Cascade_Evaluation__Fixtures
---

# base_graph()

## Connections
- [[Graph]] - `references` [EXTRACTED]
- [[Healthy network no blocked road, no facility loss.]] - `rationale_for` [EXTRACTED]
- [[graph_with_empty_roads()]] - `calls` [EXTRACTED]
- [[graph_with_heat_sensitive_facilities()]] - `calls` [EXTRACTED]
- [[graph_with_heat_sensitive_power()]] - `calls` [EXTRACTED]
- [[graph_with_power_failure()]] - `calls` [EXTRACTED]
- [[network_fixture.py]] - `contains` [EXTRACTED]
- [[networkx]] - `calls` [EXTRACTED]
- [[test_adapter_accepts_a_road_link_declared_in_either_direction()]] - `calls` [EXTRACTED]
- [[test_adapter_defaults_capacity_and_storage_when_absent()]] - `calls` [EXTRACTED]
- [[test_adapter_reads_the_layers_and_the_chain()]] - `calls` [EXTRACTED]
- [[test_asset_states_are_always_one_of_three()]] - `indirect_call` [INFERRED]
- [[test_baseline_outage_is_counted_without_any_storm()]] - `calls` [EXTRACTED]
- [[test_cascade_engine.py]] - `imports` [EXTRACTED]
- [[test_cascade_score_is_service_loss_when_that_asset_alone_fails()]] - `calls` [EXTRACTED]
- [[test_cascade_score_of_a_flooding_asset_is_reported_in_service_loss_units()]] - `calls` [EXTRACTED]
- [[test_cascade_scores_are_repeatable()]] - `calls` [EXTRACTED]
- [[test_cascade_scores_does_not_mutate_the_graph()]] - `calls` [EXTRACTED]
- [[test_cascade_scores_respect_upgrades()]] - `calls` [EXTRACTED]
- [[test_catchment_inflow_equals_total_runoff_on_a_single_chained_system()]] - `calls` [EXTRACTED]
- [[test_direct_stress_classifies_every_asset()]] - `calls` [EXTRACTED]
- [[test_evaluate_does_not_mutate_a_prebuilt_network()]] - `calls` [EXTRACTED]
- [[test_evaluate_does_not_mutate_the_hazard_or_the_upgrade_set()]] - `calls` [EXTRACTED]
- [[test_evaluate_does_not_mutate_the_input_graph()]] - `calls` [EXTRACTED]
- [[test_evaluate_is_repeatable_across_freshly_built_graphs()]] - `calls` [EXTRACTED]
- [[test_evaluate_is_repeatable_for_the_same_graph_object()]] - `calls` [EXTRACTED]
- [[test_evaluate_rejects_a_bad_hazard()]] - `calls` [EXTRACTED]
- [[test_facility_depends_on_its_power_node_only()]] - `calls` [EXTRACTED]
- [[test_hazard_model.py]] - `imports` [EXTRACTED]
- [[test_healthy_network_baseline_loses_nothing()]] - `calls` [EXTRACTED]
- [[test_heat.py]] - `imports` [EXTRACTED]
- [[test_heat_alone_without_any_marked_asset_changes_nothing()]] - `calls` [EXTRACTED]
- [[test_identical_inputs_give_identical_numbers_not_just_identical_labels()]] - `calls` [EXTRACTED]
- [[test_mass_balance.py]] - `imports` [EXTRACTED]
- [[test_mass_balance_holds_for_every_drain()]] - `calls` [EXTRACTED]
- [[test_mass_balance_holds_for_the_whole_catchment()]] - `calls` [EXTRACTED]
- [[test_mass_balance_with_a_collapsed_drain()]] - `calls` [EXTRACTED]
- [[test_no_entry_flag_falls_back_to_the_leftmost_road_node()]] - `calls` [EXTRACTED]
- [[test_no_probability_fields_are_produced()]] - `calls` [EXTRACTED]
- [[test_nothing_is_created_or_destroyed_when_the_outlet_is_closed()]] - `calls` [EXTRACTED]
- [[test_outlet_passes_the_surplus_out_of_the_system()]] - `calls` [EXTRACTED]
- [[test_over_capacity_facility_is_lost_even_when_reachable()]] - `calls` [EXTRACTED]
- [[test_passed_flow_enters_the_next_drain()]] - `calls` [EXTRACTED]
- [[test_repeatability.py]] - `indirect_call` [INFERRED]
- [[test_result_contains_every_step()]] - `calls` [EXTRACTED]
- [[test_road_blocking_uses_the_config_overflow_threshold()]] - `calls` [EXTRACTED]
- [[test_routing_is_repeatable()]] - `calls` [EXTRACTED]
- [[test_routing_is_upstream_to_downstream()]] - `calls` [EXTRACTED]
- [[test_step_order_does_not_leak_state_between_calls()]] - `calls` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Cascade_Evaluation__Fixtures