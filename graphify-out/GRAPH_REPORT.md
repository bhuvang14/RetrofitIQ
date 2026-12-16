# Graph Report - RetrofitIQ  (2026-12-16)

## Corpus Check
- Corpus is ~9,805 words - fits in a single context window. You may not need a graph.

## Summary
- 258 nodes · 660 edges · 17 communities (11 shown, 6 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 49 edges (avg confidence: 0.92)
- Token cost: 2,089 input · 2,775 output

## Community Hubs (Navigation)
- Hazard Model & Drainage Routing
- Cascade Simulation Engine
- Config & Hazard Results
- OpenCode Agent Config
- Cascade Integration Tests
- Determinism & Purity Tests
- Reachability & Blocked Roads
- Graph-to-Network Adapter
- Cascade Scoring
- API Dependencies
- Network Fixtures & Init
- Graphify Agent Instructions

## God Nodes (most connected - your core abstractions)
1. `base_graph()` - 45 edges
2. `evaluate()` - 43 edges
3. `Hazard` - 40 edges
4. `pytest` - 39 edges
5. `route_drainage()` - 37 edges
6. `Network` - 35 edges
7. `network_from_graph()` - 25 edges
8. `_step_t2()` - 17 edges
9. `graph_with_empty_roads()` - 17 edges
10. `Drain` - 15 edges

## Surprising Connections (you probably didn't know these)
- `_step_t2()` --calls--> `networkx`  [EXTRACTED]
  simulation-engine/src/cascade_engine.py → simulation-engine/requirements.txt
- `base_graph()` --calls--> `networkx`  [EXTRACTED]
  simulation-engine/tests/network_fixture.py → simulation-engine/requirements.txt
- `test_routing_is_upstream_to_downstream()` --calls--> `pytest`  [EXTRACTED]
  simulation-engine/tests/test_cascade_engine.py → simulation-engine/requirements.txt
- `test_healthy_network_baseline_loses_nothing()` --calls--> `pytest`  [EXTRACTED]
  simulation-engine/tests/test_cascade_engine.py → simulation-engine/requirements.txt
- `test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic()` --calls--> `pytest`  [EXTRACTED]
  simulation-engine/tests/test_cascade_engine.py → simulation-engine/requirements.txt

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Simulation Engine Tech Stack** — fastapi, uvicorn, pydantic, networkx, pytest, httpx [INFERRED 0.90]

## Communities (17 total, 6 thin omitted)

### Community 0 - "Hazard Model & Drainage Routing"
Cohesion: 0.09
Nodes (33): pytest, Drain, _effective_capacity(), failed_drains_from_graph(), Hazard, _is_protected(), Network, peak_flow_m3s() (+25 more)

### Community 1 - "Cascade Simulation Engine"
Cohesion: 0.09
Nodes (22): _baseline_risk(), _run(), CascadeResult, _center_of(), _default_entry(), _direct_service_loss(), _edge_segments(), _facility_drain() (+14 more)

### Community 2 - "Config & Hazard Results"
Cohesion: 0.09
Nodes (10): blocked_roads(), DrainResult, failed_power_nodes(), HazardResult, power_nodes_in_use(), power_states(), road_overflow_volume(), utilised_state() (+2 more)

### Community 3 - "OpenCode Agent Config"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 4 - "Cascade Integration Tests"
Cohesion: 0.20
Nodes (16): evaluate(), base_graph(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm(), test_direct_stress_classifies_every_asset(), test_evaluate_rejects_a_bad_hazard(), test_evaluate_rejects_a_bad_network(), test_facility_depends_on_its_power_node_only() (+8 more)

### Community 5 - "Determinism & Purity Tests"
Cohesion: 0.18
Nodes (11): _fingerprint(), test_cascade_scores_does_not_mutate_the_graph(), test_evaluate_does_not_mutate_the_hazard_or_the_upgrade_set(), test_evaluate_does_not_mutate_the_input_graph(), test_evaluate_is_repeatable_across_freshly_built_graphs(), test_evaluate_is_repeatable_for_the_same_graph_object(), test_identical_inputs_give_identical_numbers_not_just_identical_labels(), test_no_probability_fields_are_produced() (+3 more)

### Community 6 - "Reachability & Blocked Roads"
Cohesion: 0.18
Nodes (7): graph_with_a_blocked_road(), graph_with_empty_roads(), test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic(), test_cascade_reachability_is_computed_from_the_entry_node(), test_clinic_spur_blocks_alone_and_a_d3_upgrade_restores_service(), test_lost_facilities_are_reported_with_reasons(), test_storage_limit_is_never_exceeded()

### Community 7 - "Graph-to-Network Adapter"
Cohesion: 0.18
Nodes (6): network_from_graph(), test_adapter_accepts_a_road_link_declared_in_either_direction(), test_adapter_defaults_capacity_and_storage_when_absent(), test_adapter_reads_the_layers_and_the_chain(), test_mass_balance_holds_for_every_drain(), test_evaluate_does_not_mutate_a_prebuilt_network()

### Community 8 - "Cascade Scoring"
Cohesion: 0.22
Nodes (7): cascade_scores(), test_blocking_the_hospital_spur_reaches_the_hospital_too(), test_cascade_score_is_service_loss_when_that_asset_alone_fails(), test_cascade_score_of_a_flooding_asset_is_reported_in_service_loss_units(), test_cascade_scores_respect_upgrades(), test_removing_the_blockage_restores_service(), test_cascade_scores_are_repeatable()

### Community 9 - "API Dependencies"
Cohesion: 0.33
Nodes (4): fastapi, httpx, pydantic, uvicorn

### Community 11 - "Graphify Agent Instructions"
Cohesion: 0.50
Nodes (4): graphify, graphify-out/graph.json, graphify-out/GRAPH_REPORT.md, graphify-out/wiki/index.md

## Knowledge Gaps
- **7 isolated node(s):** `graphify-out/graph.json`, `graphify-out/wiki/index.md`, `graphify-out/GRAPH_REPORT.md`, `fastapi`, `uvicorn` (+2 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 102 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Hazard` connect `Hazard Model & Drainage Routing` to `Cascade Simulation Engine`, `Config & Hazard Results`, `Cascade Integration Tests`, `Determinism & Purity Tests`, `Cascade Scoring`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `base_graph()` (e.g. with `test_repeatability.py` and `test_asset_states_are_always_one_of_three()`) actually correct?**
  _`base_graph()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `graphify-out/graph.json`, `graphify-out/wiki/index.md`, `graphify-out/GRAPH_REPORT.md` to the rest of the system?**
  _7 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Hazard Model & Drainage Routing` be split into smaller, more focused modules?**
  _Cohesion score 0.08619777895293496 - nodes in this community are weakly interconnected._
- **Why does `evaluate()` connect `Cascade Integration Tests` to `Hazard Model & Drainage Routing`, `Cascade Simulation Engine`, `Determinism & Purity Tests`, `Reachability & Blocked Roads`, `Graph-to-Network Adapter`, `Cascade Scoring`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `evaluate()` (e.g. with `Hazard` and `.as_dict()`) actually correct?**
  _`evaluate()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Simulation Engine` be split into smaller, more focused modules?**
  _Cohesion score 0.08686868686868687 - nodes in this community are weakly interconnected._