# Graph Report - RetrofitIQ  (2026-12-16)

## Corpus Check
- Corpus is ~37,428 words - fits in a single context window. You may not need a graph.

## Summary
- 674 nodes · 1610 edges · 30 communities (23 shown, 7 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 56 edges (avg confidence: 0.91)
- Token cost: 18,121 input · 2,157 output

## Community Hubs (Navigation)
- Hazard Model Core
- Cascade Evaluation & Fixtures
- Frontend Simulation Client
- Cascade Engine Internals
- Contracts & Frontend Deps
- Heat Cascade Integration
- Heat Model Evaluation
- Heat Derating & Tests
- Geospatial Corridor Loader
- Heat Model Results
- Adaptation Optimiser
- Heat Sensitivity Rules
- OpenCode Agent Config
- FastAPI Backend Routes
- Backend API Tests
- Backend Engine Bridge
- Frontend TS Config
- Backend Demo Corridor
- Backend Request Models
- Heat State Mapping
- Backend Upgrade Optimiser
- Documentation Index
- Project Governance Docs
- Simulate API Contract
- Agent Workflow Doc
- Architecture Decisions
- Team Roles Doc
- Data Provenance Doc

## God Nodes (most connected - your core abstractions)
1. `Heat` - 66 edges
2. `evaluate_heat()` - 53 edges
3. `base_graph()` - 49 edges
4. `evaluate()` - 48 edges
5. `graph_with_heat_sensitive_power()` - 44 edges
6. `Hazard` - 43 edges
7. `route_drainage()` - 37 edges
8. `Network` - 36 edges
9. `evaluate_heat()` - 32 edges
10. `network_from_graph()` - 26 edges

## Surprising Connections (you probably didn't know these)
- `load_network()` --calls--> `network_from_graph()`  [INFERRED]
  geospatial/loader.py → simulation-engine/src/hazard_model.py
- `Architecture` --references--> `Project Context`  [INFERRED]
  docs/architecture.md → PROJECT_CONTEXT.md
- `Simulation Engine` --references--> `Engineering Methodology`  [INFERRED]
  simulation-engine/README.md → docs/engineering-methodology.md
- `FastAPI Backend` --implements--> `API Contract`  [INFERRED]
  backend/README.md → contracts/api.md
- `React Frontend` --references--> `API Contract`  [INFERRED]
  frontend/README.md → contracts/api.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Documentation Stack** — agents, project_context, status, docs_architecture, docs_engineering_methodology, docs_decisions, docs_team_roles, docs_agent_workflow [INFERRED 1.00]
- **P0 Vertical Slice Implementation** — frontend_app, backend_app, simulation_engine, geospatial_demo [INFERRED 0.90]

## Communities (30 total, 7 thin omitted)

### Community 0 - "Hazard Model Core"
Cohesion: 0.05
Nodes (48): blocked_roads(), Drain, DrainResult, _effective_capacity(), failed_drains_from_graph(), failed_power_nodes(), Hazard, HazardResult (+40 more)

### Community 1 - "Cascade Evaluation & Fixtures"
Cohesion: 0.07
Nodes (42): cascade_scores(), evaluate(), base_graph(), graph_with_a_blocked_road(), graph_with_empty_roads(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm(), test_blocking_the_hospital_spur_reaches_the_hospital_too() (+34 more)

### Community 2 - "Frontend Simulation Client"
Cohesion: 0.09
Nodes (42): react@^19.3.1, EXAMPLE, looksComplete(), simulate(), SimulateError, USE_MOCK, App(), run() (+34 more)

### Community 3 - "Cascade Engine Internals"
Cohesion: 0.08
Nodes (25): _baseline_risk(), _run(), CascadeResult, _center_of(), _default_entry(), _direct_service_loss(), _edge_segments(), _facility_drain() (+17 more)

### Community 4 - "Contracts & Frontend Deps"
Cohesion: 0.06
Nodes (34): dependencies, react-dom@^19.3.1, devDependencies, ajv@^8.20.0, jsdom@^31.3.0, @testing-library/react@^16.3.3, @types/react@^19.3.4, @types/react-dom@^19.3.0 (+26 more)

### Community 5 - "Heat Cascade Integration"
Cohesion: 0.07
Nodes (28): evaluate_heat(), graph_with_heat_sensitive_power(), test_a_negative_rainfall_depth_is_rejected(), test_a_non_finite_rainfall_depth_is_rejected(), test_a_true_marker_is_still_recognised_end_to_end(), test_a_valid_exposure_still_overrides_the_ambient_temperature(), test_an_asset_can_override_its_own_exposure(), test_an_undamaged_run_reports_no_derating_in_either_field() (+20 more)

### Community 6 - "Heat Model Evaluation"
Cohesion: 0.10
Nodes (19): evaluate_heat(), Heat, test_a_drain_without_a_capacity_attribute_reports_no_capacity(), test_a_malformed_capacity_on_an_unmarked_asset_is_never_read(), test_a_negative_capacity_is_rejected(), test_a_non_finite_capacity_is_rejected(), test_a_non_numeric_capacity_is_rejected(), test_a_simply_absent_capacity_stays_legal() (+11 more)

### Community 7 - "Heat Derating & Tests"
Cohesion: 0.09
Nodes (18): _clamp_factor(), heat_capacity_factor(), test_capacity_factor_is_monotonic_and_hits_the_configured_bounds(), test_capacity_factor_never_increases_with_temperature(), test_capacity_is_reduced_by_the_derating_factor(), test_crossing_the_stress_threshold_marks_the_asset_stressed(), test_extreme_temperatures_do_not_exceed_the_capacity_bounds(), test_failure_boundary_sits_exactly_where_the_load_is_reached() (+10 more)

### Community 8 - "Geospatial Corridor Loader"
Cohesion: 0.11
Nodes (11): load_corridor(), load_network(), load_upgrades(), ProvenanceError, _read_payload(), validate(), assert_heat_config(), validate_heat_config() (+3 more)

### Community 9 - "Heat Model Results"
Cohesion: 0.10
Nodes (12): asset_temperature_c(), _effective_temperature(), _finite_float(), _flag_is_true(), heat_state(), HeatAssetResult, HeatResult, _is_graph_like() (+4 more)

### Community 10 - "Adaptation Optimiser"
Cohesion: 0.18
Nodes (12): apply_upgrades(), cheapest_first(), compare_strategies(), _evaluate_plan(), _fits(), _greedy(), highest_direct_risk_first(), optimise_upgrades() (+4 more)

### Community 11 - "Heat Sensitivity Rules"
Cohesion: 0.10
Nodes (17): is_heat_sensitive(), test_a_falsey_marker_never_enables_the_heat_rule(), test_a_missing_marker_is_not_heat_sensitive(), test_a_non_numeric_rainfall_depth_is_rejected(), test_an_unreadable_marker_is_not_treated_as_an_opt_in(), test_documented_false_spellings_disable_the_marker(), test_documented_true_spellings_enable_the_marker(), test_evaluate_heat_rejects_a_bad_network() (+9 more)

### Community 12 - "OpenCode Agent Config"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 13 - "FastAPI Backend Routes"
Cohesion: 0.14
Nodes (4): _error(), health(), invalid_request(), simulate()

### Community 14 - "Backend API Tests"
Cohesion: 0.21
Nodes (11): load(), metrics(), request(), run(), test_budget_changes_the_selection(), test_invalid_input_is_rejected(), test_nan_is_rejected(), test_rainfall_changes_the_result() (+3 more)

### Community 15 - "Backend Engine Bridge"
Cohesion: 0.21
Nodes (4): _source_hash(), _digest(), _finite(), _frames()

### Community 16 - "Frontend TS Config"
Cohesion: 0.15
Nodes (12): compilerOptions, jsx, lib, module, moduleResolution, noEmit, resolveJsonModule, skipLibCheck (+4 more)

### Community 17 - "Backend Demo Corridor"
Cohesion: 0.25
Nodes (7): _attribute(), build_graph(), network_block(), _metrics(), run_simulation(), evaluate(), score()

### Community 18 - "Backend Request Models"
Cohesion: 0.27
Nodes (4): Rainfall, SimulateRequest, _Strict, write()

### Community 19 - "Heat State Mapping"
Cohesion: 0.24
Nodes (8): heat_states_from_graph(), graph_with_heat_sensitive_facilities(), test_heat_states_from_graph_agrees_with_evaluate_heat(), test_heat_states_from_graph_classifies_only_opted_in_nodes(), test_heat_states_from_graph_handles_none_and_empty_graphs(), test_heat_states_from_graph_honours_an_asset_exposure_override(), test_heat_states_from_graph_is_deterministically_ordered(), test_only_marked_assets_are_classified_by_heat()

### Community 20 - "Backend Upgrade Optimiser"
Cohesion: 0.33
Nodes (3): select_upgrades(), Selection, test_optimiser_prefers_cheaper_set_when_no_better()

### Community 21 - "Documentation Index"
Cohesion: 0.33
Nodes (6): FastAPI Backend, API Contract, Engineering Methodology, React Frontend, Geospatial Demo Data, Simulation Engine

### Community 22 - "Project Governance Docs"
Cohesion: 0.67
Nodes (3): Architecture, Project Context, Status

## Knowledge Gaps
- **9 isolated node(s):** `Status`, `Engineering Methodology`, `Architecture Decisions`, `Team Roles`, `Agent Workflow` (+4 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 248 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `base_graph()` connect `Cascade Evaluation & Fixtures` to `Hazard Model Core`, `Heat Cascade Integration`, `Heat Model Evaluation`, `Heat Derating & Tests`, `Heat State Mapping`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Heat` (e.g. with `evaluate_heat()` and `_heat_capacity_overrides()`) actually correct?**
  _`Heat` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Status`, `Engineering Methodology`, `Architecture Decisions` to the rest of the system?**
  _9 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Hazard Model Core` be split into smaller, more focused modules?**
  _Cohesion score 0.05215419501133787 - nodes in this community are weakly interconnected._
- **Why does `Hazard` connect `Hazard Model Core` to `Cascade Evaluation & Fixtures`, `Cascade Engine Internals`, `Heat Cascade Integration`, `Heat Derating & Tests`, `Heat Sensitivity Rules`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `evaluate_heat()` (e.g. with `Heat` and `.as_dict()`) actually correct?**
  _`evaluate_heat()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Evaluation & Fixtures` be split into smaller, more focused modules?**
  _Cohesion score 0.0733099209833187 - nodes in this community are weakly interconnected._