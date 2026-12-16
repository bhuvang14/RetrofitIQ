# Graph Report - RetrofitIQ  (2026-12-16)

## Corpus Check
- 26 files · ~12,931 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 7, .example 1, .ini 1)

## Summary
- 284 nodes · 714 edges · 13 communities (7 shown, 6 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 58 edges (avg confidence: 0.92)
- Token cost: 2,089 input · 2,775 output

## Graph Freshness
- Built from commit: `c27c821d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_hazard_model.py
- Cascade Simulation Engine
- DrainResult
- OpenCode Agent Config
- base_graph
- Hazard
- loader.py
- Graphify Agent Instructions

## God Nodes (most connected - your core abstractions)
1. `base_graph()` - 45 edges
2. `evaluate()` - 43 edges
3. `Hazard` - 40 edges
4. `pytest` - 39 edges
5. `route_drainage()` - 37 edges
6. `Network` - 36 edges
7. `network_from_graph()` - 27 edges
8. `graph_with_empty_roads()` - 17 edges
9. `_step_t2()` - 17 edges
10. `Drain` - 15 edges

## Surprising Connections (you probably didn't know these)
- `The corridor` --references--> `network_from_graph()`  [INFERRED]
  geospatial/README.md → simulation-engine/src/hazard_model.py
- `Files` --references--> `Network`  [INFERRED]
  geospatial/README.md → simulation-engine/src/hazard_model.py
- `load_corridor()` --calls--> `networkx`  [EXTRACTED]
  geospatial/loader.py → simulation-engine/requirements.txt
- `load_network()` --calls--> `network_from_graph()`  [INFERRED]
  geospatial/loader.py → simulation-engine/src/hazard_model.py
- `Usage` --references--> `load_network()`  [INFERRED]
  geospatial/README.md → geospatial/loader.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Simulation Engine Tech Stack** — fastapi, uvicorn, pydantic, networkx, pytest, httpx [INFERRED 0.90]

## Communities (13 total, 6 thin omitted)

### Community 0 - "test_hazard_model.py"
Cohesion: 0.08
Nodes (26): blocked_roads(), Drain, _effective_capacity(), failed_power_nodes(), _is_protected(), Network, peak_flow_m3s(), power_nodes_in_use() (+18 more)

### Community 1 - "Cascade Simulation Engine"
Cohesion: 0.08
Nodes (24): _baseline_risk(), cascade_scores(), _run(), CascadeResult, _center_of(), _default_entry(), _direct_service_loss(), _edge_segments() (+16 more)

### Community 3 - "OpenCode Agent Config"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 4 - "base_graph"
Cohesion: 0.08
Nodes (40): pytest, evaluate(), base_graph(), graph_with_a_blocked_road(), graph_with_empty_roads(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm(), test_blocking_the_hospital_spur_reaches_the_hospital_too() (+32 more)

### Community 7 - "Hazard"
Cohesion: 0.09
Nodes (21): failed_drains_from_graph(), Hazard, network_from_graph(), route_drainage(), test_adapter_accepts_a_road_link_declared_in_either_direction(), test_adapter_defaults_capacity_and_storage_when_absent(), test_adapter_reads_the_layers_and_the_chain(), test_explicit_intensity_overrides_depth_derived_intensity() (+13 more)

### Community 9 - "loader.py"
Cohesion: 0.09
Nodes (18): fastapi, load_corridor(), load_network(), load_upgrades(), ProvenanceError, _read_payload(), validate(), Costs (+10 more)

### Community 11 - "Graphify Agent Instructions"
Cohesion: 0.50
Nodes (4): graphify, graphify-out/graph.json, graphify-out/GRAPH_REPORT.md, graphify-out/wiki/index.md

## Knowledge Gaps
- **7 isolated node(s):** `graphify-out/graph.json`, `graphify-out/GRAPH_REPORT.md`, `graphify-out/wiki/index.md`, `fastapi`, `httpx` (+2 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 113 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Network` connect `test_hazard_model.py` to `loader.py`, `Cascade Simulation Engine`, `Hazard`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `base_graph()` (e.g. with `test_repeatability.py` and `test_asset_states_are_always_one_of_three()`) actually correct?**
  _`base_graph()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `graphify-out/graph.json`, `graphify-out/GRAPH_REPORT.md`, `graphify-out/wiki/index.md` to the rest of the system?**
  _7 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_hazard_model.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07529411764705882 - nodes in this community are weakly interconnected._
- **Why does `network_from_graph()` connect `Hazard` to `test_hazard_model.py`, `Cascade Simulation Engine`, `DrainResult`, `base_graph`, `loader.py`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `evaluate()` (e.g. with `Hazard` and `.as_dict()`) actually correct?**
  _`evaluate()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Simulation Engine` be split into smaller, more focused modules?**
  _Cohesion score 0.07686274509803921 - nodes in this community are weakly interconnected._