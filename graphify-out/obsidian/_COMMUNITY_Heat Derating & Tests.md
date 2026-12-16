---
type: community
members: 31
---

# Heat Derating & Tests

**Members:** 31 nodes

## Members
- [[Changing the configured stress factor must change the derating.]] - rationale - simulation-engine/tests/test_heat.py
- [[Fraction of nominal capacity available at ``temperature_c``. The derating is…]] - rationale - simulation-engine/src/heat_model.py
- [[Heat hazard tests ambient temperature - derated capacity - cascade. The heat…]] - rationale - simulation-engine/tests/test_heat.py
- [[Only non-finite values are rejected; the finite range stays open.]] - rationale - simulation-engine/tests/test_heat.py
- [[Regression pin for the exact window that used to contradict itself.]] - rationale - simulation-engine/tests/test_heat.py
- [[The rainfall entry point keeps its own hazard shape.]] - rationale - simulation-engine/tests/test_heat.py
- [[The ramp ends on HEAT_STRESS_CAPACITY_FACTOR; the failure factor is a step.…]] - rationale - simulation-engine/tests/test_heat.py
- [[The two rules must agree about the same reading. The original defect…]] - rationale - simulation-engine/tests/test_heat.py
- [[Utilisation reaches 1.0 only at the failure temperature, so failure flips…]] - rationale - simulation-engine/tests/test_heat.py
- [[_clamp_factor()]] - code - simulation-engine/src/heat_model.py
- [[heat_capacity_factor()]] - code - simulation-engine/src/heat_model.py
- [[test_capacity_factor_is_monotonic_and_hits_the_configured_bounds()]] - code - simulation-engine/tests/test_heat.py
- [[test_capacity_factor_never_increases_with_temperature()]] - code - simulation-engine/tests/test_heat.py
- [[test_capacity_is_reduced_by_the_derating_factor()]] - code - simulation-engine/tests/test_heat.py
- [[test_crossing_the_stress_threshold_marks_the_asset_stressed()]] - code - simulation-engine/tests/test_heat.py
- [[test_effective_temperature_snaps_onto_a_threshold()]] - code - simulation-engine/tests/test_heat.py
- [[test_extreme_temperatures_do_not_exceed_the_capacity_bounds()]] - code - simulation-engine/tests/test_heat.py
- [[test_failure_boundary_sits_exactly_where_the_load_is_reached()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat.py]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_thresholds_are_the_documented_user_assumptions()]] - code - simulation-engine/tests/test_heat.py
- [[test_missing_temperature_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_nan_temperature_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_non_numeric_temperature_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_rain_metadata_on_the_rainfall_path_is_untouched()]] - code - simulation-engine/tests/test_heat.py
- [[test_state_and_capacity_factor_never_contradict_each_other()]] - code - simulation-engine/tests/test_heat.py
- [[test_stress_capacity_factor_actually_drives_the_ramp()]] - code - simulation-engine/tests/test_heat.py
- [[test_stress_ramp_is_anchored_on_the_stress_factor_not_the_failure_factor()]] - code - simulation-engine/tests/test_heat.py
- [[test_the_eps_band_below_the_failure_temperature_is_consistent()]] - code - simulation-engine/tests/test_heat.py
- [[test_the_eps_band_below_the_stress_temperature_is_consistent()]] - code - simulation-engine/tests/test_heat.py
- [[test_the_two_marker_spelling_sets_do_not_overlap()]] - code - simulation-engine/tests/test_heat.py
- [[test_very_large_but_finite_temperatures_are_still_accepted()]] - code - simulation-engine/tests/test_heat.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Heat_Derating__Tests
SORT file.name ASC
```

## Connections to other communities
- 35 edges to [[_COMMUNITY_Heat Cascade Integration]]
- 26 edges to [[_COMMUNITY_Heat Model Evaluation]]
- 19 edges to [[_COMMUNITY_Heat Sensitivity Rules]]
- 10 edges to [[_COMMUNITY_Heat Model Results]]
- 7 edges to [[_COMMUNITY_Cascade Evaluation & Fixtures]]
- 7 edges to [[_COMMUNITY_Heat State Mapping]]
- 4 edges to [[_COMMUNITY_Geospatial Corridor Loader]]
- 3 edges to [[_COMMUNITY_Hazard Model Core]]
- 1 edge to [[_COMMUNITY_Cascade Engine Internals]]

## Top bridge nodes
- [[test_heat.py]] - degree 107, connects to 9 communities
- [[test_rain_metadata_on_the_rainfall_path_is_untouched()]] - degree 5, connects to 3 communities
- [[heat_capacity_factor()]] - degree 18, connects to 2 communities
- [[test_failure_boundary_sits_exactly_where_the_load_is_reached()]] - degree 6, connects to 2 communities
- [[test_capacity_is_reduced_by_the_derating_factor()]] - degree 5, connects to 2 communities