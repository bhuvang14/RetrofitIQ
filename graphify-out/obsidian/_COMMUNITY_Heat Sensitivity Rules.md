---
type: community
members: 24
---

# Heat Sensitivity Rules

**Members:** 24 nodes

## Members
- [[A typo is a caller error; only ``is_heat_sensitive`` softens it to False.]] - rationale - simulation-engine/tests/test_heat.py
- [[An ambiguous marker must not fail the whole run for unrelated assets.]] - rationale - simulation-engine/tests/test_heat.py
- [[H8 the accepted boolean spellings are a documented contract.]] - rationale - simulation-engine/tests/test_heat.py
- [[NaN was rejected but both infinities slipped through. Both are nonsense as a…]] - rationale - simulation-engine/tests/test_heat.py
- [[The shared boundary rejects them for every entry point, not just heat.]] - rationale - simulation-engine/tests/test_heat.py
- [[True when a node opts into the heat rule. Only a node explicitly marked…]] - rationale - simulation-engine/src/heat_model.py
- [[is_heat_sensitive()]] - code - simulation-engine/src/heat_model.py
- [[parametrize_3]] - code
- [[test_a_falsey_marker_never_enables_the_heat_rule()]] - code - simulation-engine/tests/test_heat.py
- [[test_a_missing_marker_is_not_heat_sensitive()]] - code - simulation-engine/tests/test_heat.py
- [[test_a_non_numeric_rainfall_depth_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_an_unreadable_marker_is_not_treated_as_an_opt_in()]] - code - simulation-engine/tests/test_heat.py
- [[test_documented_false_spellings_disable_the_marker()]] - code - simulation-engine/tests/test_heat.py
- [[test_documented_true_spellings_enable_the_marker()]] - code - simulation-engine/tests/test_heat.py
- [[test_evaluate_heat_rejects_a_bad_network()]] - code - simulation-engine/tests/test_heat.py
- [[test_failure_threshold_classification()]] - code - simulation-engine/tests/test_heat.py
- [[test_infinite_temperature_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_invalid_heat_configurations_are_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_multi_graphs_are_rejected_on_the_rainfall_path_too()]] - code - simulation-engine/tests/test_heat.py
- [[test_multi_graphs_are_rejected_with_a_clear_type_error()]] - code - simulation-engine/tests/test_heat.py
- [[test_non_numeric_exposure_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_only_a_true_marker_enables_the_heat_rule()]] - code - simulation-engine/tests/test_heat.py
- [[test_stress_threshold_classification()]] - code - simulation-engine/tests/test_heat.py
- [[test_undocumented_marker_spellings_are_rejected_by_the_helper()]] - code - simulation-engine/tests/test_heat.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Heat_Sensitivity_Rules
SORT file.name ASC
```

## Connections to other communities
- 19 edges to [[_COMMUNITY_Heat Derating & Tests]]
- 11 edges to [[_COMMUNITY_Heat Cascade Integration]]
- 9 edges to [[_COMMUNITY_Heat Model Evaluation]]
- 6 edges to [[_COMMUNITY_Heat Model Results]]
- 1 edge to [[_COMMUNITY_Hazard Model Core]]
- 1 edge to [[_COMMUNITY_Cascade Evaluation & Fixtures]]
- 1 edge to [[_COMMUNITY_Heat State Mapping]]
- 1 edge to [[_COMMUNITY_Geospatial Corridor Loader]]

## Top bridge nodes
- [[parametrize_3]] - degree 23, connects to 3 communities
- [[is_heat_sensitive()]] - degree 13, connects to 3 communities
- [[test_an_unreadable_marker_is_not_treated_as_an_opt_in()]] - degree 7, connects to 3 communities
- [[test_a_non_numeric_rainfall_depth_is_rejected()]] - degree 5, connects to 3 communities
- [[test_multi_graphs_are_rejected_on_the_rainfall_path_too()]] - degree 5, connects to 3 communities