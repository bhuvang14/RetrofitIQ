---
source_file: "simulation-engine/tests/test_cascade_engine.py"
type: "code"
community: "Cascade Evaluation & Fixtures"
location: "L1"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Cascade_Evaluation__Fixtures
---

# test_cascade_engine.py

## Connections
- [[Hazard]] - `imports` [EXTRACTED]
- [[The end-to-end cascade tests rain - drain overflow - blocked road - lost…]] - `rationale_for` [EXTRACTED]
- [[base_graph()]] - `imports` [EXTRACTED]
- [[cascade_engine.py]] - `imports_from` [EXTRACTED]
- [[cascade_scores()]] - `imports` [EXTRACTED]
- [[config.py]] - `imports_from` [EXTRACTED]
- [[evaluate()]] - `imports` [EXTRACTED]
- [[facility_priority()]] - `imports` [EXTRACTED]
- [[graph_with_empty_roads()]] - `imports` [EXTRACTED]
- [[graph_with_power_failure()]] - `imports` [EXTRACTED]
- [[hazard_model.py]] - `imports_from` [EXTRACTED]
- [[network_fixture.py]] - `imports_from` [EXTRACTED]
- [[networkx]] - `imports` [EXTRACTED]
- [[pytest]] - `imports` [EXTRACTED]
- [[src__init__.py]] - `imports_from` [EXTRACTED]
- [[test_baseline_outage_is_counted_without_any_storm()]] - `contains` [EXTRACTED]
- [[test_blocking_the_hospital_spur_reaches_the_hospital_too()]] - `contains` [EXTRACTED]
- [[test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic()]] - `contains` [EXTRACTED]
- [[test_cascade_reachability_is_computed_from_the_entry_node()]] - `contains` [EXTRACTED]
- [[test_cascade_score_is_service_loss_when_that_asset_alone_fails()]] - `contains` [EXTRACTED]
- [[test_cascade_score_of_a_flooding_asset_is_reported_in_service_loss_units()]] - `contains` [EXTRACTED]
- [[test_cascade_scores_respect_upgrades()]] - `contains` [EXTRACTED]
- [[test_clinic_spur_blocks_alone_and_a_d3_upgrade_restores_service()]] - `contains` [EXTRACTED]
- [[test_direct_stress_classifies_every_asset()]] - `contains` [EXTRACTED]
- [[test_evaluate_rejects_a_bad_hazard()]] - `contains` [EXTRACTED]
- [[test_evaluate_rejects_a_bad_network()]] - `contains` [EXTRACTED]
- [[test_facility_depends_on_its_power_node_only()]] - `contains` [EXTRACTED]
- [[test_healthy_network_baseline_loses_nothing()]] - `contains` [EXTRACTED]
- [[test_lost_facilities_are_reported_with_reasons()]] - `contains` [EXTRACTED]
- [[test_no_entry_flag_falls_back_to_the_leftmost_road_node()]] - `contains` [EXTRACTED]
- [[test_over_capacity_facility_is_lost_even_when_reachable()]] - `contains` [EXTRACTED]
- [[test_power_failure_reaches_both_facilities_through_the_pump()]] - `contains` [EXTRACTED]
- [[test_priority_weight_falls_back_to_service_type_then_to_one()]] - `contains` [EXTRACTED]
- [[test_removing_the_blockage_restores_service()]] - `contains` [EXTRACTED]
- [[test_result_contains_every_step()]] - `contains` [EXTRACTED]
- [[test_routing_is_upstream_to_downstream()]] - `contains` [EXTRACTED]
- [[test_service_loss_is_the_sum_of_priority_weights()]] - `contains` [EXTRACTED]
- [[test_steps_run_in_the_declared_order()]] - `contains` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Cascade_Evaluation__Fixtures