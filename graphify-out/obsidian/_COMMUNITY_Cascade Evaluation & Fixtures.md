---
type: community
members: 68
---

# Cascade Evaluation & Fixtures

**Members:** 68 nodes

## Members
- [[A hand-built six-node demo network shared by the test suite. Six functional…]] - rationale - simulation-engine/tests/network_fixture.py
- [[A run with upgrades must not affect the next un-upgraded run.]] - rationale - simulation-engine/tests/test_repeatability.py
- [[Cascade score of every asset = service loss when that asset alone fails. The…]] - rationale - simulation-engine/src/cascade_engine.py
- [[Full chain D1D3 overflow - R3 impassable - clinic unreachable - 8 lost.]] - rationale - simulation-engine/tests/test_cascade_engine.py
- [[Graph]] - code
- [[Healthy network no blocked road, no facility loss.]] - rationale - simulation-engine/tests/network_fixture.py
- [[Repeatability and purity tests. The engine is deterministic by construction no…]] - rationale - simulation-engine/tests/test_repeatability.py
- [[Run the full cascade and return the result. No side effects. ``upgrades`` is a…]] - rationale - simulation-engine/src/cascade_engine.py
- [[Same storm, one upgrade the flooded drain is cleared and nothing is lost.]] - rationale - simulation-engine/tests/test_cascade_engine.py
- [[Simulation engine deterministic rainfall-runoff hazard and cascade model.]] - rationale - simulation-engine/src/__init__.py
- [[Stable JSON rendering of a cascade result.]] - rationale - simulation-engine/tests/test_repeatability.py
- [[The end-to-end cascade tests rain - drain overflow - blocked road - lost…]] - rationale - simulation-engine/tests/test_cascade_engine.py
- [[The outlet floods the clinic spur only; clearing D3 brings the clinic back.]] - rationale - simulation-engine/tests/test_cascade_engine.py
- [[Variant that floods the chain past the clinic spur, cutting the clinic off.…]] - rationale - simulation-engine/tests/network_fixture.py
- [[Variant where the storm is large enough to close the road over D1 too.]] - rationale - simulation-engine/tests/network_fixture.py
- [[Variant whose only substation has zero capacity, so both facilities lose power.]] - rationale - simulation-engine/tests/network_fixture.py
- [[_fingerprint()]] - code - simulation-engine/tests/test_repeatability.py
- [[base_graph()]] - code - simulation-engine/tests/network_fixture.py
- [[cascade_scores()]] - code - simulation-engine/src/cascade_engine.py
- [[copy]] - concept
- [[evaluate()]] - code - simulation-engine/src/cascade_engine.py
- [[graph_with_a_blocked_road()]] - code - simulation-engine/tests/network_fixture.py
- [[graph_with_empty_roads()]] - code - simulation-engine/tests/network_fixture.py
- [[graph_with_power_failure()]] - code - simulation-engine/tests/network_fixture.py
- [[json]] - concept
- [[network_fixture.py]] - code - simulation-engine/tests/network_fixture.py
- [[networkx]] - concept
- [[parametrize_2]] - code
- [[skip]] - code
- [[src__init__.py]] - code - simulation-engine/src/__init__.py
- [[test_asset_states_are_always_one_of_three()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_baseline_outage_is_counted_without_any_storm()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_blocking_the_hospital_spur_reaches_the_hospital_too()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_cascade_engine.py]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_cascade_reachability_is_computed_from_the_entry_node()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_cascade_score_is_service_loss_when_that_asset_alone_fails()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_cascade_score_of_a_flooding_asset_is_reported_in_service_loss_units()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_cascade_scores_are_repeatable()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_cascade_scores_does_not_mutate_the_graph()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_cascade_scores_respect_upgrades()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_clinic_spur_blocks_alone_and_a_d3_upgrade_restores_service()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_direct_stress_classifies_every_asset()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_evaluate_does_not_mutate_a_prebuilt_network()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_evaluate_does_not_mutate_the_hazard_or_the_upgrade_set()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_evaluate_does_not_mutate_the_input_graph()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_evaluate_is_repeatable_across_freshly_built_graphs()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_evaluate_is_repeatable_for_the_same_graph_object()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_evaluate_rejects_a_bad_hazard()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_evaluate_rejects_a_bad_network()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_facility_depends_on_its_power_node_only()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_healthy_network_baseline_loses_nothing()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_identical_inputs_give_identical_numbers_not_just_identical_labels()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_lost_facilities_are_reported_with_reasons()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_no_entry_flag_falls_back_to_the_leftmost_road_node()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_no_probability_fields_are_produced()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_over_capacity_facility_is_lost_even_when_reachable()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_power_failure_reaches_both_facilities_through_the_pump()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_priority_weight_falls_back_to_service_type_then_to_one()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_removing_the_blockage_restores_service()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_repeatability.py]] - code - simulation-engine/tests/test_repeatability.py
- [[test_repeatability_across_scenarios()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_result_contains_every_step()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_routing_is_repeatable()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_routing_is_upstream_to_downstream()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_service_loss_is_the_sum_of_priority_weights()]] - code - simulation-engine/tests/test_cascade_engine.py
- [[test_step_order_does_not_leak_state_between_calls()]] - code - simulation-engine/tests/test_repeatability.py
- [[test_steps_run_in_the_declared_order()]] - code - simulation-engine/tests/test_cascade_engine.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Cascade_Evaluation__Fixtures
SORT file.name ASC
```

## Connections to other communities
- 54 edges to [[_COMMUNITY_Hazard Model Core]]
- 22 edges to [[_COMMUNITY_Cascade Engine Internals]]
- 7 edges to [[_COMMUNITY_Heat Derating & Tests]]
- 7 edges to [[_COMMUNITY_Geospatial Corridor Loader]]
- 6 edges to [[_COMMUNITY_Adaptation Optimiser]]
- 3 edges to [[_COMMUNITY_Heat State Mapping]]
- 3 edges to [[_COMMUNITY_Heat Cascade Integration]]
- 3 edges to [[_COMMUNITY_Backend API Tests]]
- 3 edges to [[_COMMUNITY_Backend Engine Bridge]]
- 2 edges to [[_COMMUNITY_Backend Demo Corridor]]
- 2 edges to [[_COMMUNITY_Backend Request Models]]
- 1 edge to [[_COMMUNITY_Heat Sensitivity Rules]]
- 1 edge to [[_COMMUNITY_Heat Model Evaluation]]
- 1 edge to [[_COMMUNITY_Heat Model Results]]

## Top bridge nodes
- [[base_graph()]] - degree 49, connects to 5 communities
- [[evaluate()]] - degree 48, connects to 5 communities
- [[network_fixture.py]] - degree 15, connects to 5 communities
- [[json]] - degree 15, connects to 5 communities
- [[src__init__.py]] - degree 11, connects to 5 communities