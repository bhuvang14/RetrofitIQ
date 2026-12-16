---
source_file: "simulation-engine/tests/test_repeatability.py"
type: "code"
community: "Cascade Evaluation & Fixtures"
location: "L1"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Cascade_Evaluation__Fixtures
---

# test_repeatability.py

## Connections
- [[Hazard]] - `imports` [EXTRACTED]
- [[Repeatability and purity tests. The engine is deterministic by construction no…]] - `rationale_for` [EXTRACTED]
- [[_fingerprint()]] - `contains` [EXTRACTED]
- [[base_graph()]] - `indirect_call` [INFERRED]
- [[cascade_engine.py]] - `imports_from` [EXTRACTED]
- [[copy]] - `imports` [EXTRACTED]
- [[evaluate()]] - `imports` [EXTRACTED]
- [[graph_with_empty_roads()]] - `indirect_call` [INFERRED]
- [[graph_with_power_failure()]] - `indirect_call` [INFERRED]
- [[hazard_model.py]] - `imports_from` [EXTRACTED]
- [[json]] - `imports` [EXTRACTED]
- [[network_fixture.py]] - `imports_from` [EXTRACTED]
- [[pytest]] - `imports` [EXTRACTED]
- [[route_drainage()]] - `imports` [EXTRACTED]
- [[src__init__.py]] - `imports_from` [EXTRACTED]
- [[test_asset_states_are_always_one_of_three()]] - `contains` [EXTRACTED]
- [[test_cascade_scores_are_repeatable()]] - `contains` [EXTRACTED]
- [[test_cascade_scores_does_not_mutate_the_graph()]] - `contains` [EXTRACTED]
- [[test_evaluate_does_not_mutate_a_prebuilt_network()]] - `contains` [EXTRACTED]
- [[test_evaluate_does_not_mutate_the_hazard_or_the_upgrade_set()]] - `contains` [EXTRACTED]
- [[test_evaluate_does_not_mutate_the_input_graph()]] - `contains` [EXTRACTED]
- [[test_evaluate_is_repeatable_across_freshly_built_graphs()]] - `contains` [EXTRACTED]
- [[test_evaluate_is_repeatable_for_the_same_graph_object()]] - `contains` [EXTRACTED]
- [[test_identical_inputs_give_identical_numbers_not_just_identical_labels()]] - `contains` [EXTRACTED]
- [[test_no_probability_fields_are_produced()]] - `contains` [EXTRACTED]
- [[test_repeatability_across_scenarios()]] - `contains` [EXTRACTED]
- [[test_routing_is_repeatable()]] - `contains` [EXTRACTED]
- [[test_step_order_does_not_leak_state_between_calls()]] - `contains` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Cascade_Evaluation__Fixtures