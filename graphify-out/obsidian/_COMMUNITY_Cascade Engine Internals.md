---
type: community
members: 51
---

# Cascade Engine Internals

**Members:** 51 nodes

## Members
- [[dot-as_dict()_3]] - code - simulation-engine/src/cascade_engine.py
- [[dot-service_loss_breakdown()]] - code - simulation-engine/src/cascade_engine.py
- [[Access point of a facility the road node it hangs off.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Any_2]] - code
- [[Baseline no failures, no storm effects, intrinsic outages only.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Cascade blocked roads, dead pumps, powerless clinics, lost access.]] - rationale - simulation-engine/src/cascade_engine.py
- [[CascadeResult]] - code - simulation-engine/src/cascade_engine.py
- [[Coerce a rainfall depth to a finite, non-negative number of millimetres.…]] - rationale - simulation-engine/src/cascade_engine.py
- [[Deterministic four-step cascade over the layered infrastructure graph. Steps…]] - rationale - simulation-engine/src/cascade_engine.py
- [[Direct stress route the rain and classify every asset.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Effective capacity per heat-sensitive asset, after any heat derating. Returns…]] - rationale - simulation-engine/src/cascade_engine.py
- [[Entry node explicit flag first, then the graph's leftmost road node.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Everything the four steps produced, in JSON-friendly form.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Execute t0 - t1 - t2 - t3 in order, feeding each step's context.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Heat result of this run, or an empty one when no heat hazard was given.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Impact tally using the t1t2 findings only (no third-order effects).]] - rationale - simulation-engine/src/cascade_engine.py
- [[Intrinsic risk flags for facilities that need no storm to be lost.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Power distribution edges between power nodes.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Priority weight of a critical service, explicit attribute first.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Remaining traversable master edges once blocked roads are removed. ``blocked``…]] - rationale - simulation-engine/src/cascade_engine.py
- [[Road segments the reachability walk may traverse.]] - rationale - simulation-engine/src/cascade_engine.py
- [[Roads closed by a structural failure rather than by drain overflow. A drain…]] - rationale - simulation-engine/src/cascade_engine.py
- [[Service impact weight every facility that is unreachableunpoweredover…]] - rationale - simulation-engine/src/cascade_engine.py
- [[Substation a critical service depends on, explicit attribute first. When a…]] - rationale - simulation-engine/src/cascade_engine.py
- [[True when a power node is protected by an upgrade in ``upgrades``.]] - rationale - simulation-engine/src/cascade_engine.py
- [[_baseline_risk()]] - code - simulation-engine/src/cascade_engine.py
- [[_center_of()]] - code - simulation-engine/src/cascade_engine.py
- [[_default_entry()]] - code - simulation-engine/src/cascade_engine.py
- [[_direct_service_loss()]] - code - simulation-engine/src/cascade_engine.py
- [[_edge_segments()]] - code - simulation-engine/src/cascade_engine.py
- [[_facility_drain()]] - code - simulation-engine/src/cascade_engine.py
- [[_facility_power()]] - code - simulation-engine/src/cascade_engine.py
- [[_failure_blocked_roads()]] - code - simulation-engine/src/cascade_engine.py
- [[_heat_capacity_overrides()]] - code - simulation-engine/src/cascade_engine.py
- [[_heat_result()]] - code - simulation-engine/src/cascade_engine.py
- [[_is_upgraded_power()]] - code - simulation-engine/src/cascade_engine.py
- [[_layer_nodes()]] - code - simulation-engine/src/cascade_engine.py
- [[_power_view()]] - code - simulation-engine/src/cascade_engine.py
- [[_resolve_network()]] - code - simulation-engine/src/cascade_engine.py
- [[_road_view()]] - code - simulation-engine/src/cascade_engine.py
- [[_run()]] - code - simulation-engine/src/cascade_engine.py
- [[_run_steps()]] - code - simulation-engine/src/cascade_engine.py
- [[_step_t0()]] - code - simulation-engine/src/cascade_engine.py
- [[_step_t1()]] - code - simulation-engine/src/cascade_engine.py
- [[_step_t2()]] - code - simulation-engine/src/cascade_engine.py
- [[_step_t3()]] - code - simulation-engine/src/cascade_engine.py
- [[_validate_rain_depth_mm()]] - code - simulation-engine/src/cascade_engine.py
- [[``hazard_model.power_states`` plus substations flagged offline in the graph.]] - rationale - simulation-engine/src/cascade_engine.py
- [[cascade_engine.py]] - code - simulation-engine/src/cascade_engine.py
- [[facility_priority()]] - code - simulation-engine/src/cascade_engine.py
- [[power_states_with_offline_voltage()]] - code - simulation-engine/src/cascade_engine.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Cascade_Engine_Internals
SORT file.name ASC
```

## Connections to other communities
- 32 edges to [[_COMMUNITY_Hazard Model Core]]
- 22 edges to [[_COMMUNITY_Cascade Evaluation & Fixtures]]
- 12 edges to [[_COMMUNITY_Heat Cascade Integration]]
- 4 edges to [[_COMMUNITY_Heat Model Results]]
- 3 edges to [[_COMMUNITY_Heat Model Evaluation]]
- 2 edges to [[_COMMUNITY_Geospatial Corridor Loader]]
- 1 edge to [[_COMMUNITY_Adaptation Optimiser]]
- 1 edge to [[_COMMUNITY_Heat Derating & Tests]]
- 1 edge to [[_COMMUNITY_Backend Upgrade Optimiser]]

## Top bridge nodes
- [[cascade_engine.py]] - degree 45, connects to 9 communities
- [[_run_steps()]] - degree 12, connects to 3 communities
- [[_resolve_network()]] - degree 7, connects to 3 communities
- [[_heat_result()]] - degree 6, connects to 3 communities
- [[Any_2]] - degree 26, connects to 2 communities