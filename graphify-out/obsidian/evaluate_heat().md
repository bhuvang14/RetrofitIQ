---
source_file: "simulation-engine/src/cascade_engine.py"
type: "code"
community: "Heat Cascade Integration"
location: "L699"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Heat_Cascade_Integration
---

# evaluate_heat()

## Connections
- [[dot-as_dict()_4]] - `calls` [INFERRED]
- [[Any_2]] - `references` [EXTRACTED]
- [[CascadeResult]] - `calls` [EXTRACTED]
- [[Hazard]] - `calls` [EXTRACTED]
- [[Heat]] - `uses` [INFERRED]
- [[Run the cascade driven by an ambient-temperature hazard instead of rain. The…]] - `rationale_for` [EXTRACTED]
- [[_baseline_risk()]] - `calls` [EXTRACTED]
- [[_default_entry()]] - `calls` [EXTRACTED]
- [[_direct_service_loss()]] - `calls` [EXTRACTED]
- [[_heat_result()]] - `calls` [EXTRACTED]
- [[_layer_nodes()]] - `calls` [EXTRACTED]
- [[_resolve_network()]] - `calls` [EXTRACTED]
- [[_run_steps()]] - `calls` [EXTRACTED]
- [[_validate_rain_depth_mm()]] - `calls` [EXTRACTED]
- [[cascade_engine.py]] - `contains` [EXTRACTED]
- [[facility_priority()]] - `calls` [EXTRACTED]
- [[test_a_negative_rainfall_depth_is_rejected()]] - `calls` [EXTRACTED]
- [[test_a_non_finite_rainfall_depth_is_rejected()]] - `calls` [EXTRACTED]
- [[test_a_non_numeric_rainfall_depth_is_rejected()]] - `calls` [EXTRACTED]
- [[test_a_true_marker_is_still_recognised_end_to_end()]] - `calls` [EXTRACTED]
- [[test_a_valid_exposure_still_overrides_the_ambient_temperature()]] - `calls` [EXTRACTED]
- [[test_an_asset_can_override_its_own_exposure()]] - `calls` [EXTRACTED]
- [[test_an_undamaged_run_reports_no_derating_in_either_field()]] - `calls` [EXTRACTED]
- [[test_an_unreadable_exposure_on_an_unmarked_node_is_ignored()]] - `calls` [EXTRACTED]
- [[test_an_unreadable_marker_is_not_treated_as_an_opt_in()]] - `calls` [EXTRACTED]
- [[test_an_upgrade_restores_nominal_capacity_and_prevents_the_cascade()]] - `calls` [EXTRACTED]
- [[test_capacity_is_reduced_by_the_derating_factor()]] - `calls` [EXTRACTED]
- [[test_cascade_exposes_the_unit_separated_fields()]] - `calls` [EXTRACTED]
- [[test_combined_metadata_preserves_the_rainfall_depth()]] - `calls` [EXTRACTED]
- [[test_cool_temperature_leaves_everything_normal()]] - `calls` [EXTRACTED]
- [[test_crossing_the_failure_threshold_fails_the_asset_and_its_dependents()]] - `calls` [EXTRACTED]
- [[test_crossing_the_stress_threshold_marks_the_asset_stressed()]] - `calls` [EXTRACTED]
- [[test_evaluate_heat_rejects_a_bad_network()]] - `calls` [EXTRACTED]
- [[test_evaluate_heat_rejects_a_non_heat_hazard()]] - `calls` [EXTRACTED]
- [[test_failure_boundary_sits_exactly_where_the_load_is_reached()]] - `calls` [EXTRACTED]
- [[test_heat.py]] - `imports` [EXTRACTED]
- [[test_heat_alone_without_any_marked_asset_changes_nothing()]] - `calls` [EXTRACTED]
- [[test_heat_evaluation_does_not_mutate_the_graph_or_the_hazard()]] - `calls` [EXTRACTED]
- [[test_heat_evaluation_is_repeatable()]] - `calls` [EXTRACTED]
- [[test_heat_impact_is_monotonic_in_temperature()]] - `calls` [EXTRACTED]
- [[test_heat_metadata_keeps_its_documented_threshold_keys()]] - `calls` [EXTRACTED]
- [[test_heat_only_metadata_reports_a_zero_rainfall()]] - `calls` [EXTRACTED]
- [[test_heat_plus_rain_combines_both_hazards()]] - `calls` [EXTRACTED]
- [[test_heat_propagates_through_power_to_pumps_and_facilities()]] - `calls` [EXTRACTED]
- [[test_multi_graphs_are_rejected_with_a_clear_type_error()]] - `calls` [EXTRACTED]
- [[test_non_finite_exposure_is_rejected()]] - `calls` [EXTRACTED]
- [[test_non_numeric_exposure_is_rejected()]] - `calls` [EXTRACTED]
- [[test_only_marked_assets_are_classified_by_heat()]] - `calls` [EXTRACTED]
- [[test_roads_are_not_blocked_by_heat_alone()]] - `calls` [EXTRACTED]
- [[test_simple_and_directed_graphs_are_still_accepted()]] - `calls` [EXTRACTED]
- [[test_the_ramp_midpoint_does_not_by_itself_fail_the_substation()]] - `calls` [EXTRACTED]
- [[test_the_string_false_does_not_switch_on_a_heat_sensitive_asset()]] - `calls` [EXTRACTED]
- [[test_valid_rainfall_depths_are_still_accepted()]] - `calls` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Heat_Cascade_Integration