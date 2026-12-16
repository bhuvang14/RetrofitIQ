# Graph Report - RetrofitIQ  (2026-12-16)

## Corpus Check
- 88 files · ~40,384 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 8, .example 1, .ini 1)

## Summary
- 780 nodes · 1754 edges · 40 communities (29 shown, 11 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 57 edges (avg confidence: 0.91)
- Token cost: 20,210 input · 4,932 output

## Graph Freshness
- Built from commit: `0f4d3cc7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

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
- simulate.py
- Frontend TS Config
- datasets.py
- Backend Request Models
- Heat State Mapping
- Backend Upgrade Optimiser
- Documentation Index
- RetrofitIQ
- engine.py
- Simulate API Contract
- Agent Workflow Doc
- Architecture Decisions
- Team Roles Doc
- Data Provenance Doc
- Running RetrofitIQ end to end
- task.md
- pull_request_template.md
- Bengaluru Data Sources and Data-Readiness Procedure
- bug_report.md
- validate_heat_config
- Applying the RetrofitIQ bootstrap package
- Claude Code Instructions — RetrofitIQ
- .claude/CLAUDE.md
- scripts/README.md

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
- `FastAPI Backend` --implements--> `API Contract`  [INFERRED]
  backend/README.md → contracts/api.md
- `FastAPI Backend` --calls--> `Simulation Engine`  [INFERRED]
  backend/README.md → simulation-engine/README.md
- `React Frontend` --references--> `API Contract`  [INFERRED]
  frontend/README.md → contracts/api.md
- `Geospatial Demo Data` --calls--> `Simulation Engine`  [INFERRED]
  geospatial/README.md → simulation-engine/README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **P0 Vertical Slice Implementation** — frontend_app, backend_app, simulation_engine, geospatial_demo [INFERRED 0.90]
- **Core Documentation Stack** — agents, project_context, status, docs_architecture, docs_engineering_methodology, docs_decisions, docs_team_roles, docs_agent_workflow [INFERRED 1.00]

## Communities (40 total, 11 thin omitted)

### Community 0 - "Hazard Model Core"
Cohesion: 0.05
Nodes (48): blocked_roads(), Drain, DrainResult, _effective_capacity(), failed_drains_from_graph(), failed_power_nodes(), Hazard, HazardResult (+40 more)

### Community 1 - "Cascade Evaluation & Fixtures"
Cohesion: 0.07
Nodes (43): build_graph(), cascade_scores(), evaluate(), base_graph(), graph_with_a_blocked_road(), graph_with_empty_roads(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm() (+35 more)

### Community 2 - "Frontend Simulation Client"
Cohesion: 0.07
Nodes (48): call(), getAreas(), looksComplete(), mockAreas(), savedExample(), simulate(), SimulateError, USE_MOCK (+40 more)

### Community 3 - "Cascade Engine Internals"
Cohesion: 0.07
Nodes (25): _baseline_risk(), _run(), CascadeResult, _center_of(), _default_entry(), _direct_service_loss(), _edge_segments(), _facility_drain() (+17 more)

### Community 4 - "Contracts & Frontend Deps"
Cohesion: 0.06
Nodes (35): dependencies, react@^19.3.1, react-dom@^19.3.1, devDependencies, ajv@^8.20.0, jsdom@^31.3.0, @playwright/test@^1.66.0, @testing-library/react@^16.3.3 (+27 more)

### Community 5 - "Heat Cascade Integration"
Cohesion: 0.07
Nodes (28): evaluate_heat(), graph_with_heat_sensitive_power(), test_a_negative_rainfall_depth_is_rejected(), test_a_non_finite_rainfall_depth_is_rejected(), test_a_true_marker_is_still_recognised_end_to_end(), test_a_valid_exposure_still_overrides_the_ambient_temperature(), test_an_asset_can_override_its_own_exposure(), test_an_undamaged_run_reports_no_derating_in_either_field() (+20 more)

### Community 6 - "Heat Model Evaluation"
Cohesion: 0.09
Nodes (22): evaluate_heat(), Heat, test_a_drain_without_a_capacity_attribute_reports_no_capacity(), test_a_malformed_capacity_on_an_unmarked_asset_is_never_read(), test_a_negative_capacity_is_rejected(), test_a_non_finite_capacity_is_rejected(), test_a_non_numeric_capacity_is_rejected(), test_a_simply_absent_capacity_stays_legal() (+14 more)

### Community 7 - "Heat Derating & Tests"
Cohesion: 0.09
Nodes (19): _effective_temperature(), heat_capacity_factor(), heat_state(), test_capacity_factor_is_monotonic_and_hits_the_configured_bounds(), test_capacity_factor_never_increases_with_temperature(), test_capacity_is_reduced_by_the_derating_factor(), test_crossing_the_stress_threshold_marks_the_asset_stressed(), test_extreme_temperatures_do_not_exceed_the_capacity_bounds() (+11 more)

### Community 8 - "Geospatial Corridor Loader"
Cohesion: 0.19
Nodes (6): load_corridor(), load_network(), load_upgrades(), ProvenanceError, _read_payload(), validate()

### Community 9 - "Heat Model Results"
Cohesion: 0.11
Nodes (10): asset_temperature_c(), _clamp_factor(), _finite_float(), _flag_is_true(), HeatAssetResult, HeatResult, _is_graph_like(), _is_upgraded() (+2 more)

### Community 10 - "Adaptation Optimiser"
Cohesion: 0.18
Nodes (12): apply_upgrades(), cheapest_first(), compare_strategies(), _evaluate_plan(), _fits(), _greedy(), highest_direct_risk_first(), optimise_upgrades() (+4 more)

### Community 11 - "Heat Sensitivity Rules"
Cohesion: 0.11
Nodes (15): is_heat_sensitive(), test_a_falsey_marker_never_enables_the_heat_rule(), test_a_missing_marker_is_not_heat_sensitive(), test_a_non_numeric_rainfall_depth_is_rejected(), test_an_unreadable_marker_is_not_treated_as_an_opt_in(), test_documented_false_spellings_disable_the_marker(), test_documented_true_spellings_enable_the_marker(), test_evaluate_heat_rejects_a_bad_network() (+7 more)

### Community 12 - "OpenCode Agent Config"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 13 - "FastAPI Backend Routes"
Cohesion: 0.11
Nodes (6): areas(), _error(), health(), invalid_request(), simulate(), ScenarioError

### Community 14 - "Backend API Tests"
Cohesion: 0.12
Nodes (20): load(), metrics(), request(), run(), test_budget_changes_the_selection(), test_invalid_input_is_rejected(), test_nan_is_rejected(), test_rainfall_changes_the_result() (+12 more)

### Community 15 - "simulate.py"
Cohesion: 0.21
Nodes (6): _digest(), _finite(), _frames(), _metrics(), run_simulation(), _select()

### Community 16 - "Frontend TS Config"
Cohesion: 0.15
Nodes (12): compilerOptions, jsx, lib, module, moduleResolution, noEmit, resolveJsonModule, skipLibCheck (+4 more)

### Community 17 - "datasets.py"
Cohesion: 0.18
Nodes (4): _attributes(), Dataset, _fixture(), _load_engine_fixtures()

### Community 18 - "Backend Request Models"
Cohesion: 0.27
Nodes (3): Rainfall, SimulateRequest, _Strict

### Community 19 - "Heat State Mapping"
Cohesion: 0.24
Nodes (8): heat_states_from_graph(), graph_with_heat_sensitive_facilities(), test_heat_states_from_graph_agrees_with_evaluate_heat(), test_heat_states_from_graph_classifies_only_opted_in_nodes(), test_heat_states_from_graph_handles_none_and_empty_graphs(), test_heat_states_from_graph_honours_an_asset_exposure_override(), test_heat_states_from_graph_is_deterministically_ordered(), test_only_marked_assets_are_classified_by_heat()

### Community 21 - "Documentation Index"
Cohesion: 0.33
Nodes (6): FastAPI Backend, API Contract, Engineering Methodology, React Frontend, Geospatial Demo Data, Simulation Engine

### Community 22 - "RetrofitIQ"
Cohesion: 0.15
Nodes (12): Architecture, Project Context, Current status, Data honesty and provenance, Engineering boundaries, First-time setup, Repository layout, RetrofitIQ (+4 more)

### Community 30 - "Running RetrofitIQ end to end"
Cohesion: 0.20
Nodes (9): Datasets, Endpoints, Environment variables, Example, Known limitations, Running RetrofitIQ end to end, Start the backend, Start the frontend (+1 more)

### Community 31 - "task.md"
Cohesion: 0.25
Nodes (7): Acceptance criteria, Assumptions and limitations, Context and dependencies, Inputs and outputs, Objective, Owner / module, Tests and verification

### Community 32 - "pull_request_template.md"
Cohesion: 0.25
Nodes (7): Contract compatibility, Data and engineering honesty, Integration, Ownership / module, Screenshots / sample output, Summary, Validation

### Community 33 - "Bengaluru Data Sources and Data-Readiness Procedure"
Cohesion: 0.29
Nodes (6): Area selection gate, Bengaluru Data Sources and Data-Readiness Procedure, Candidate sources to verify, Do not select the study area by reputation alone, Rainfall resolution warning, Required manifest

### Community 34 - "bug_report.md"
Cohesion: 0.29
Nodes (6): Environment, Expected behaviour, Logs or screenshots, Relevant assumptions or provenance, Steps to reproduce, What happened?

### Community 35 - "validate_heat_config"
Cohesion: 0.29
Nodes (5): assert_heat_config(), validate_heat_config(), test_the_configuration_validator_accepts_the_documented_defaults(), test_the_live_heat_configuration_satisfies_its_invariants(), test_the_validator_reads_the_live_constants_by_default()

### Community 36 - "Applying the RetrofitIQ bootstrap package"
Cohesion: 0.50
Nodes (3): Applying the RetrofitIQ bootstrap package, Important, Safe application workflow (PowerShell)

## Knowledge Gaps
- **8 isolated node(s):** `React Frontend`, `Geospatial Demo Data`, `Engineering Methodology`, `Simulate API Contract`, `Agent Workflow` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 317 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `base_graph()` connect `Cascade Evaluation & Fixtures` to `Hazard Model Core`, `Heat Cascade Integration`, `Heat Model Evaluation`, `Heat Derating & Tests`, `Heat State Mapping`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Heat` (e.g. with `evaluate_heat()` and `_heat_capacity_overrides()`) actually correct?**
  _`Heat` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `React Frontend`, `Geospatial Demo Data`, `Engineering Methodology` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Hazard Model Core` be split into smaller, more focused modules?**
  _Cohesion score 0.0502814987381091 - nodes in this community are weakly interconnected._
- **Why does `Hazard` connect `Hazard Model Core` to `Cascade Evaluation & Fixtures`, `Cascade Engine Internals`, `Heat Cascade Integration`, `Heat Derating & Tests`, `Heat Sensitivity Rules`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `evaluate_heat()` (e.g. with `Heat` and `.as_dict()`) actually correct?**
  _`evaluate_heat()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Evaluation & Fixtures` be split into smaller, more focused modules?**
  _Cohesion score 0.06956521739130435 - nodes in this community are weakly interconnected._