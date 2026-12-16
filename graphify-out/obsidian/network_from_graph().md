---
source_file: "simulation-engine/src/hazard_model.py"
type: "code"
community: "Hazard Model Core"
location: "L565"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Hazard_Model_Core
---

# network_from_graph()

## Connections
- [[Any]] - `references` [EXTRACTED]
- [[Build the routing catalogue from a layered networkx graph. Drainage nodes carry…]] - `rationale_for` [EXTRACTED]
- [[Drain]] - `calls` [EXTRACTED]
- [[Network]] - `calls` [EXTRACTED]
- [[_is_drain()]] - `contains` [EXTRACTED]
- [[_is_power()]] - `contains` [EXTRACTED]
- [[_is_road()]] - `contains` [EXTRACTED]
- [[_resolve_network()]] - `calls` [EXTRACTED]
- [[cascade_engine.py]] - `imports` [EXTRACTED]
- [[hazard_model.py]] - `contains` [EXTRACTED]
- [[load_network()]] - `calls` [INFERRED]
- [[test_adapter_accepts_a_road_link_declared_in_either_direction()]] - `calls` [EXTRACTED]
- [[test_adapter_defaults_capacity_and_storage_when_absent()]] - `calls` [EXTRACTED]
- [[test_adapter_reads_the_layers_and_the_chain()]] - `calls` [EXTRACTED]
- [[test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic()]] - `calls` [EXTRACTED]
- [[test_catchment_inflow_equals_total_runoff_on_a_single_chained_system()]] - `calls` [EXTRACTED]
- [[test_evaluate_does_not_mutate_a_prebuilt_network()]] - `calls` [EXTRACTED]
- [[test_mass_balance_holds_for_every_drain()]] - `calls` [EXTRACTED]
- [[test_mass_balance_holds_for_the_whole_catchment()]] - `calls` [EXTRACTED]
- [[test_mass_balance_with_a_collapsed_drain()]] - `calls` [EXTRACTED]
- [[test_nothing_is_created_or_destroyed_when_the_outlet_is_closed()]] - `calls` [EXTRACTED]
- [[test_outlet_passes_the_surplus_out_of_the_system()]] - `calls` [EXTRACTED]
- [[test_passed_flow_enters_the_next_drain()]] - `calls` [EXTRACTED]
- [[test_road_blocking_uses_the_config_overflow_threshold()]] - `calls` [EXTRACTED]
- [[test_routing_is_repeatable()]] - `calls` [EXTRACTED]
- [[test_storage_limit_is_never_exceeded()]] - `calls` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Hazard_Model_Core