---
type: community
members: 10
---

# Heat State Mapping

**Members:** 10 nodes

## Members
- [[Heat state per heat-sensitive node, keyed by node name.]] - rationale - simulation-engine/src/heat_model.py
- [[Variant marking a road, a drain and a facility heat-sensitive. Used to show the…]] - rationale - simulation-engine/tests/network_fixture.py
- [[graph_with_heat_sensitive_facilities()]] - code - simulation-engine/tests/network_fixture.py
- [[heat_states_from_graph()]] - code - simulation-engine/src/heat_model.py
- [[test_heat_states_from_graph_agrees_with_evaluate_heat()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_states_from_graph_classifies_only_opted_in_nodes()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_states_from_graph_handles_none_and_empty_graphs()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_states_from_graph_honours_an_asset_exposure_override()]] - code - simulation-engine/tests/test_heat.py
- [[test_heat_states_from_graph_is_deterministically_ordered()]] - code - simulation-engine/tests/test_heat.py
- [[test_only_marked_assets_are_classified_by_heat()]] - code - simulation-engine/tests/test_heat.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Heat_State_Mapping
SORT file.name ASC
```

## Connections to other communities
- 7 edges to [[_COMMUNITY_Heat Derating & Tests]]
- 4 edges to [[_COMMUNITY_Heat Model Results]]
- 3 edges to [[_COMMUNITY_Heat Model Evaluation]]
- 3 edges to [[_COMMUNITY_Cascade Evaluation & Fixtures]]
- 2 edges to [[_COMMUNITY_Heat Cascade Integration]]
- 1 edge to [[_COMMUNITY_Heat Sensitivity Rules]]

## Top bridge nodes
- [[test_only_marked_assets_are_classified_by_heat()]] - degree 4, connects to 3 communities
- [[heat_states_from_graph()]] - degree 11, connects to 2 communities
- [[graph_with_heat_sensitive_facilities()]] - degree 9, connects to 2 communities
- [[test_heat_states_from_graph_agrees_with_evaluate_heat()]] - degree 5, connects to 2 communities
- [[test_heat_states_from_graph_honours_an_asset_exposure_override()]] - degree 3, connects to 2 communities