---
type: community
members: 28
---

# Heat Model Results

**Members:** 28 nodes

## Members
- [[dot-as_dict()_5]] - code - simulation-engine/src/heat_model.py
- [[dot-as_dict()_6]] - code - simulation-engine/src/heat_model.py
- [[dot-failed_assets()]] - code - simulation-engine/src/heat_model.py
- [[Ambient temperature summary plus the per-asset heat result. Derating is…]] - rationale - simulation-engine/src/heat_model.py
- [[Any_4]] - code
- [[Coerce a node attribute to a finite float, or raise a typed error.]] - rationale - simulation-engine/src/heat_model.py
- [[Deterministic heat result for a single asset.]] - rationale - simulation-engine/src/heat_model.py
- [[Deterministic heat-stress model for ambient-temperature hazards. The model is…]] - rationale - simulation-engine/src/heat_model.py
- [[HeatAssetResult]] - code - simulation-engine/src/heat_model.py
- [[HeatResult]] - code - simulation-engine/src/heat_model.py
- [[Map an ambient temperature onto one of the three deterministic states. At or…]] - rationale - simulation-engine/src/heat_model.py
- [[Nominal capacity of a node, in whatever unit the network uses. Returns ``None``…]] - rationale - simulation-engine/src/heat_model.py
- [[Read a boolean node attribute, rejecting ambiguous spellings. Only the boolean…]] - rationale - simulation-engine/src/heat_model.py
- [[Snap a temperature onto a threshold when it is within ``_EPS`` of one.…]] - rationale - simulation-engine/src/heat_model.py
- [[Temperature an asset sees its own exposure, else the ambient value. The…]] - rationale - simulation-engine/src/heat_model.py
- [[True when ``graph`` offers the read-only networkx surface this module uses.]] - rationale - simulation-engine/src/heat_model.py
- [[_effective_temperature()]] - code - simulation-engine/src/heat_model.py
- [[_finite_float()]] - code - simulation-engine/src/heat_model.py
- [[_flag_is_true()]] - code - simulation-engine/src/heat_model.py
- [[_is_graph_like()]] - code - simulation-engine/src/heat_model.py
- [[_is_upgraded()]] - code - simulation-engine/src/heat_model.py
- [[_nominal_capacity()]] - code - simulation-engine/src/heat_model.py
- [[asset_temperature_c()]] - code - simulation-engine/src/heat_model.py
- [[heat_model.py]] - code - simulation-engine/src/heat_model.py
- [[heat_state()]] - code - simulation-engine/src/heat_model.py
- [[math]] - concept
- [[test_asset_temperature_defaults_to_the_ambient_value()]] - code - simulation-engine/tests/test_heat.py
- [[test_thresholds_are_inclusive_at_both_bounds()]] - code - simulation-engine/tests/test_heat.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Heat_Model_Results
SORT file.name ASC
```

## Connections to other communities
- 12 edges to [[_COMMUNITY_Heat Model Evaluation]]
- 10 edges to [[_COMMUNITY_Heat Derating & Tests]]
- 6 edges to [[_COMMUNITY_Heat Sensitivity Rules]]
- 4 edges to [[_COMMUNITY_Cascade Engine Internals]]
- 4 edges to [[_COMMUNITY_Heat State Mapping]]
- 3 edges to [[_COMMUNITY_Hazard Model Core]]
- 2 edges to [[_COMMUNITY_Backend Engine Bridge]]
- 2 edges to [[_COMMUNITY_Geospatial Corridor Loader]]
- 1 edge to [[_COMMUNITY_Cascade Evaluation & Fixtures]]
- 1 edge to [[_COMMUNITY_Backend Upgrade Optimiser]]

## Top bridge nodes
- [[heat_model.py]] - degree 25, connects to 9 communities
- [[heat_state()]] - degree 13, connects to 4 communities
- [[Any_4]] - degree 12, connects to 3 communities
- [[math]] - degree 10, connects to 3 communities
- [[asset_temperature_c()]] - degree 7, connects to 2 communities