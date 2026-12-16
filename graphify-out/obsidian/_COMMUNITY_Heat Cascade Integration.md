---
type: community
members: 43
---

# Heat Cascade Integration

**Members:** 43 nodes

## Members
- [[A NaN exposure used to read as cool, hiding the hazard entirely.]] - rationale - simulation-engine/tests/test_heat.py
- [[A heat event and a storm can be evaluated together without interference.]] - rationale - simulation-engine/tests/test_heat.py
- [[A shaded asset can stay cool while the ambient temperature is extreme.]] - rationale - simulation-engine/tests/test_heat.py
- [[Heat is not a flood it blocks no road and cuts off no facility by reachability.]] - rationale - simulation-engine/tests/test_heat.py
- [[Hotter never means less loss on this network.]] - rationale - simulation-engine/tests/test_heat.py
- [[NaN used to pass silently no runoff, and a clean-looking catchment.]] - rationale - simulation-engine/tests/test_heat.py
- [[Only opted-in assets are asked for their exposure, so strays do not raise.]] - rationale - simulation-engine/tests/test_heat.py
- [[Partial derating is not failure the load is what decides.]] - rationale - simulation-engine/tests/test_heat.py
- [[Run the cascade driven by an ambient-temperature hazard instead of rain. The…]] - rationale - simulation-engine/src/cascade_engine.py
- [[The full chain hot substation - derated - failed - pump stops - services…]] - rationale - simulation-engine/tests/test_heat.py
- [[The opt-in path is unchanged for the documented boolean form.]] - rationale - simulation-engine/tests/test_heat.py
- [[The original defect a combined run advertised itself as heat-only.]] - rationale - simulation-engine/tests/test_heat.py
- [[The original defect bool(false) is True, so a serialised flag turned heat on.]] - rationale - simulation-engine/tests/test_heat.py
- [[Variant whose substation is marked heat-sensitive. Every other asset is left…]] - rationale - simulation-engine/tests/network_fixture.py
- [[evaluate_heat()]] - code - simulation-engine/src/cascade_engine.py
- [[fingerprint()]] - code - simulation-engine/tests/test_heat.py
- [[graph_with_heat_sensitive_power()]] - code - simulation-engine/tests/network_fixture.py
- [[test_a_negative_rainfall_depth_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_a_non_finite_rainfall_depth_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_a_true_marker_is_still_recognised_end_to_end()]] - code - simulation-engine/tests/test_heat.py
- [[test_a_valid_exposure_still_overrides_the_ambient_temperature()]] - code - simulation-engine/tests/test_heat.py
- [[test_an_asset_can_override_its_own_exposure()]] - code - simulation-engine/tests/test_heat.py
- [[test_an_undamaged_run_reports_no_derating_in_either_field()]] - code - simulation-engine/tests/test_heat.py
- [[test_an_unreadable_exposure_on_an_unmarked_node_is_ignored()]] - code - simulation-engine/tests/test_heat.py
- [[test_an_upgrade_restores_nominal_capacity_and_prevents_the_cascade()]] - code - simulation-engine/tests/test_heat.py
- [[test_cascade_exposes_the_unit_separated_fields()]] - code - simulation-engine/tests/test_heat.py
- [[test_combined_metadata_preserves_the_rainfall_depth()]] - code - simulation-engine/tests/test_heat.py
- [[test_cool_temperature_leaves_everything_normal()]] - code - simulation-engine/tests/test_heat.py
- [[test_crossing_the_failure_threshold_fails_the_asset_and_its_dependents()]] - code - simulation-engine/tests/test_heat.py
- [[test_evaluate_heat_rejects_a_non_heat_hazard()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_evaluation_does_not_mutate_the_graph_or_the_hazard()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_evaluation_is_repeatable()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_impact_is_monotonic_in_temperature()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_metadata_keeps_its_documented_threshold_keys()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_only_metadata_reports_a_zero_rainfall()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_plus_rain_combines_both_hazards()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_propagates_through_power_to_pumps_and_facilities()]] - code - simulation-engine/tests/test_heat.py
- [[test_non_finite_exposure_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_roads_are_not_blocked_by_heat_alone()]] - code - simulation-engine/tests/test_heat.py
- [[test_simple_and_directed_graphs_are_still_accepted()]] - code - simulation-engine/tests/test_heat.py
- [[test_the_ramp_midpoint_does_not_by_itself_fail_the_substation()]] - code - simulation-engine/tests/test_heat.py
- [[test_the_string_false_does_not_switch_on_a_heat_sensitive_asset()]] - code - simulation-engine/tests/test_heat.py
- [[test_valid_rainfall_depths_are_still_accepted()]] - code - simulation-engine/tests/test_heat.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Heat_Cascade_Integration
SORT file.name ASC
```

## Connections to other communities
- 35 edges to [[_COMMUNITY_Heat Derating & Tests]]
- 34 edges to [[_COMMUNITY_Heat Model Evaluation]]
- 12 edges to [[_COMMUNITY_Cascade Engine Internals]]
- 11 edges to [[_COMMUNITY_Heat Sensitivity Rules]]
- 3 edges to [[_COMMUNITY_Cascade Evaluation & Fixtures]]
- 2 edges to [[_COMMUNITY_Heat State Mapping]]
- 1 edge to [[_COMMUNITY_Hazard Model Core]]

## Top bridge nodes
- [[evaluate_heat()]] - degree 53, connects to 6 communities
- [[graph_with_heat_sensitive_power()]] - degree 44, connects to 5 communities
- [[test_a_non_finite_rainfall_depth_is_rejected()]] - degree 6, connects to 3 communities
- [[test_non_finite_exposure_is_rejected()]] - degree 6, connects to 3 communities
- [[test_the_string_false_does_not_switch_on_a_heat_sensitive_asset()]] - degree 6, connects to 3 communities