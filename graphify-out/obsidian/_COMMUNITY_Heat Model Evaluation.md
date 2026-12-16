---
type: community
members: 32
---

# Heat Model Evaluation

**Members:** 32 nodes

## Members
- [[dot-__post_init__()]] - code - simulation-engine/src/heat_model.py
- [[dot-as_dict()_4]] - code - simulation-engine/src/heat_model.py
- [[A network that never opted in is unaffected, however hot it gets.]] - rationale - simulation-engine/tests/test_heat.py
- [[A typo used to degrade silently to no capacity.]] - rationale - simulation-engine/tests/test_heat.py
- [[An ambient-temperature event. ``temperature_c`` alone is enough it is the…]] - rationale - simulation-engine/src/heat_model.py
- [[An asset reported ``failed`` must carry no capacity in the same result.]] - rationale - simulation-engine/tests/test_heat.py
- [[Classify and derate every heat-sensitive asset on ``graph``. Read-only neither…]] - rationale - simulation-engine/src/heat_model.py
- [[Heat]] - code - simulation-engine/src/heat_model.py
- [[Missing is a legitimate nothing to derate, unlike malformed.]] - rationale - simulation-engine/tests/test_heat.py
- [[NaN used to propagate into available_capacity and on into the cascade.]] - rationale - simulation-engine/tests/test_heat.py
- [[Only heat-sensitive assets are derated, so strays elsewhere are ignored.]] - rationale - simulation-engine/tests/test_heat.py
- [[The original defect ``derated`` fell back to the dimensionless factor. An…]] - rationale - simulation-engine/tests/test_heat.py
- [[Validation rejects non-graphs, not empty graphs.]] - rationale - simulation-engine/tests/test_heat.py
- [[``None`` stays the documented no graph case rather than an error.]] - rationale - simulation-engine/tests/test_heat.py
- [[evaluate_heat()_1]] - code - simulation-engine/src/heat_model.py
- [[test_a_drain_without_a_capacity_attribute_reports_no_capacity()]] - code - simulation-engine/tests/test_heat.py
- [[test_a_malformed_capacity_on_an_unmarked_asset_is_never_read()]] - code - simulation-engine/tests/test_heat.py
- [[test_a_negative_capacity_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_a_non_finite_capacity_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_a_non_numeric_capacity_is_rejected()]] - code - simulation-engine/tests/test_heat.py
- [[test_a_simply_absent_capacity_stays_legal()]] - code - simulation-engine/tests/test_heat.py
- [[test_an_asset_without_a_nominal_capacity_never_reports_a_bare_factor()]] - code - simulation-engine/tests/test_heat.py
- [[test_an_empty_but_real_graph_is_still_a_valid_network()]] - code - simulation-engine/tests/test_heat.py
- [[test_derated_capacity_carries_only_actual_capacities()]] - code - simulation-engine/tests/test_heat.py
- [[test_derated_capacity_is_reported_in_the_heat_result()]] - code - simulation-engine/tests/test_heat.py
- [[test_derated_fraction_is_dimensionless_for_every_derated_asset()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_alone_without_any_marked_asset_changes_nothing()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_module_exposes_only_deterministic_helpers()]] - code - simulation-engine/tests/test_heat.py
- [[test_none_graph_is_an_explicit_empty_result()]] - code - simulation-engine/tests/test_heat.py
- [[test_reported_state_matches_the_capacity_step_it_took()]] - code - simulation-engine/tests/test_heat.py
- [[test_the_capacity_fallback_keys_are_validated_too()]] - code - simulation-engine/tests/test_heat.py
- [[test_zero_capacity_is_accepted_and_stays_zero()]] - code - simulation-engine/tests/test_heat.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Heat_Model_Evaluation
SORT file.name ASC
```

## Connections to other communities
- 34 edges to [[_COMMUNITY_Heat Cascade Integration]]
- 26 edges to [[_COMMUNITY_Heat Derating & Tests]]
- 12 edges to [[_COMMUNITY_Heat Model Results]]
- 9 edges to [[_COMMUNITY_Heat Sensitivity Rules]]
- 3 edges to [[_COMMUNITY_Heat State Mapping]]
- 3 edges to [[_COMMUNITY_Cascade Engine Internals]]
- 1 edge to [[_COMMUNITY_Cascade Evaluation & Fixtures]]

## Top bridge nodes
- [[Heat]] - degree 66, connects to 6 communities
- [[evaluate_heat()_1]] - degree 32, connects to 5 communities
- [[test_reported_state_matches_the_capacity_step_it_took()]] - degree 6, connects to 3 communities
- [[test_heat_alone_without_any_marked_asset_changes_nothing()]] - degree 5, connects to 3 communities
- [[test_a_malformed_capacity_on_an_unmarked_asset_is_never_read()]] - degree 5, connects to 2 communities