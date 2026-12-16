# Graph Report - RetrofitIQ  (2026-12-17)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 1658 nodes · 3269 edges · 118 communities (97 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 84 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6d3bc966`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- pytest
- Cascade Evaluation & Fixtures
- datasets.py
- Cascade Engine Internals
- Contracts & Frontend Deps
- Heat Cascade Integration
- Heat Model Evaluation
- Heat Derating & Tests
- adaptation_sim.py
- evaluate_heat
- package.json
- properties
- OpenCode Agent Config
- FastAPI Backend Routes
- Backend API Tests
- test_engine_integration.py
- Frontend TS Config
- frontend/App.tsx
- Backend Request Models
- App.test.tsx
- ReportBody.tsx
- Documentation Index
- with
- network_from_graph
- Test Package Marker
- Simulate API Contract
- Agent Workflow Doc
- Architecture Decisions
- Team Roles Doc
- Data Provenance Doc
- context.py
- record_demo.py
- hot_still_day.json
- Simulator.tsx
- types.ts
- models.py
- src/App.tsx
- HazardResult
- json
- ambulance_route
- ambulance_route
- ambulance_route
- ambulance_route
- Asset
- Dashboard.tsx
- AreaSimulation.tsx
- compilerOptions
- Hazard
- after
- after
- after
- request
- after
- after
- after
- after
- after
- request
- baseline
- rainfall
- baseline
- request
- air_quality
- baseline
- baseline
- task.md
- pull_request_template.md
- Bengaluru Data Sources and Data-Readiness Procedure
- bug_report.md
- RetrofitIQ finishing work — progress
- intervention
- intervention
- intervention
- intervention
- manifest.json
- Applying the RetrofitIQ bootstrap package
- network
- network
- network
- network
- AGENTS.md
- Claude Code Instructions — RetrofitIQ
- affected_assets
- after
- baseline
- cascade_events
- affected_assets
- after
- baseline
- cascade_events
- affected_assets
- after
- baseline
- cascade_events
- affected_assets
- after
- baseline
- cascade_events
- Simulation Engine
- Backend — RetrofitIQ
- .claude/CLAUDE.md
- dev.sh
- scripts/README.md
- Backend Requirements
- Graphify Skill
- API Contract — RetrofitIQ
- Agent Workflow
- Bengaluru Data Sources
- Architecture Decisions
- Team Roles and File Ownership
- Frontend Entry Point
- RetrofitIQ — Progress Report
- RetrofitIQ README
- Data Provenance Register
- Simulation Engine Requirements
- RetrofitIQ — Shared Development Status

## God Nodes (most connected - your core abstractions)
1. `Heat` - 72 edges
2. `evaluate()` - 55 edges
3. `Hazard` - 49 edges
4. `base_graph()` - 49 edges
5. `evaluate_heat()` - 46 edges
6. `graph_with_heat_sensitive_power()` - 44 edges
7. `route_drainage()` - 37 edges
8. `Network` - 36 edges
9. `evaluate_heat()` - 33 edges
10. `network_from_graph()` - 26 edges

## Surprising Connections (you probably didn't know these)
- `RetrofitIQ Pitch Preview` --references--> `Demo script`  [EXTRACTED]
  visuals-and-pitch/pitch/Team18_Abyss_preview.png → docs/DEMO.md
- `load_network()` --calls--> `network_from_graph()`  [INFERRED]
  geospatial/loader.py → simulation-engine/src/hazard_model.py
- `test_every_value_has_a_provenance_class()` --calls--> `load_corridor()`  [EXTRACTED]
  simulation-engine/tests/geospatial/test_loader.py → geospatial/loader.py
- `test_exact_size_and_layers()` --calls--> `load_corridor()`  [EXTRACTED]
  simulation-engine/tests/geospatial/test_loader.py → geospatial/loader.py
- `test_required_attributes()` --calls--> `load_corridor()`  [EXTRACTED]
  simulation-engine/tests/geospatial/test_loader.py → geospatial/loader.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **P0 Vertical Slice Implementation** — frontend_app, simulation_engine, geospatial_demo [INFERRED 0.90]
- **Core Documentation Stack** — agents, project_context, docs_architecture, docs_engineering_methodology, docs_decisions, docs_agent_workflow [INFERRED 1.00]
- **RetrofitIQ End-to-End Flow** — frontend_src_main, docs_end_to_end__ref__backend_app_main, docs_end_to_end__ref__simulation_engine [INFERRED 1.00]

## Communities (118 total, 21 thin omitted)

### Community 0 - "pytest"
Cohesion: 0.08
Nodes (39): evaluate(), base_graph(), graph_with_a_blocked_road(), graph_with_empty_roads(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm(), test_blocking_the_hospital_spur_reaches_the_hospital_too(), test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic() (+31 more)

### Community 1 - "Cascade Evaluation & Fixtures"
Cohesion: 0.07
Nodes (32): ask(), _converse(), CopilotUnavailable, _figures(), _lost(), make_client(), _matches(), _reply() (+24 more)

### Community 2 - "datasets.py"
Cohesion: 0.06
Nodes (28): build_graph(), _attributes(), Dataset, _fixture(), _koramangala(), _koramangala_real(), build_graph(), _load_engine_fixtures() (+20 more)

### Community 3 - "Cascade Engine Internals"
Cohesion: 0.07
Nodes (27): _baseline_risk(), cascade_scores(), _run(), CascadeResult, _center_of(), _default_entry(), _direct_service_loss(), _edge_segments() (+19 more)

### Community 4 - "Contracts & Frontend Deps"
Cohesion: 0.06
Nodes (32): validate_heat_config(), _clamp_factor(), heat_capacity_factor(), heat_state(), graph_with_heat_sensitive_facilities(), test_capacity_factor_is_monotonic_and_hits_the_configured_bounds(), test_capacity_factor_never_increases_with_temperature(), test_capacity_is_reduced_by_the_derating_factor() (+24 more)

### Community 5 - "Heat Cascade Integration"
Cohesion: 0.08
Nodes (29): assert_heat_config(), air_quality_indicators(), aqi_band(), evaluate_scenario(), _finite(), Scenario, ScenarioResult, wind_effects() (+21 more)

### Community 6 - "Heat Model Evaluation"
Cohesion: 0.07
Nodes (19): _source_hash(), select_upgrades(), Selection, accessibility(), choke_points(), dependencies(), drainage(), events() (+11 more)

### Community 7 - "Heat Derating & Tests"
Cohesion: 0.10
Nodes (26): Drain, _effective_capacity(), failed_drains_from_graph(), failed_power_nodes(), _is_protected(), Network, peak_flow_m3s(), power_nodes_in_use() (+18 more)

### Community 8 - "adaptation_sim.py"
Cohesion: 0.13
Nodes (24): apply_upgrades(), benefit_per_rupee(), cheapest_first(), _check_budget(), compare_strategies(), _evaluate_plan(), _fits(), _greedy() (+16 more)

### Community 9 - "evaluate_heat"
Cohesion: 0.07
Nodes (28): evaluate_heat(), graph_with_heat_sensitive_power(), test_a_negative_rainfall_depth_is_rejected(), test_a_non_finite_rainfall_depth_is_rejected(), test_a_true_marker_is_still_recognised_end_to_end(), test_a_valid_exposure_still_overrides_the_ambient_temperature(), test_an_asset_can_override_its_own_exposure(), test_an_undamaged_run_reports_no_derating_in_either_field() (+20 more)

### Community 10 - "package.json"
Cohesion: 0.06
Nodes (31): devDependencies, ajv@^8.20.0, jsdom@^31.3.0, @playwright/test@^1.66.0, @testing-library/react@^16.3.3, @types/react@^19.3.4, @types/react-dom@^19.3.0, typescript@^7.0.2 (+23 more)

### Community 11 - "properties"
Cohesion: 0.05
Nodes (39): additionalProperties, description, type, description, type, additionalProperties, properties, required (+31 more)

### Community 12 - "OpenCode Agent Config"
Cohesion: 0.11
Nodes (17): along(), build(), nearest_drain(), drain_file(), drain_points(), junction_index(), edge(), inside() (+9 more)

### Community 13 - "FastAPI Backend Routes"
Cohesion: 0.06
Nodes (31): Before you start, Demo script, Recorded Demo Scenarios, Offline fallback, Storyline, Three scripted scenarios, FastAPI App, Simulation Engine (+23 more)

### Community 14 - "Backend API Tests"
Cohesion: 0.10
Nodes (19): evaluate_heat(), Heat, test_a_drain_without_a_capacity_attribute_reports_no_capacity(), test_a_malformed_capacity_on_an_unmarked_asset_is_never_read(), test_a_negative_capacity_is_rejected(), test_a_non_finite_capacity_is_rejected(), test_a_non_numeric_capacity_is_rejected(), test_a_simply_absent_capacity_stays_legal() (+11 more)

### Community 15 - "test_engine_integration.py"
Cohesion: 0.13
Nodes (20): load(), metrics(), request(), run(), test_budget_changes_the_selection(), test_invalid_input_is_rejected(), test_nan_is_rejected(), test_rainfall_changes_the_result() (+12 more)

### Community 16 - "Frontend TS Config"
Cohesion: 0.10
Nodes (13): asset_temperature_c(), _effective_temperature(), _finite_float(), _flag_is_true(), heat_states_from_graph(), HeatAssetResult, HeatResult, _is_graph_like() (+5 more)

### Community 17 - "frontend/App.tsx"
Cohesion: 0.08
Nodes (7): App(), fromHash(), ModuleId, moduleMetric(), moduleNumber(), MODULES, RouteId

### Community 18 - "Backend Request Models"
Cohesion: 0.11
Nodes (8): areas(), ask_copilot(), _error(), health(), invalid_request(), sensitivity(), simulate(), ScenarioError

### Community 19 - "App.test.tsx"
Cohesion: 0.10
Nodes (20): dependencies, react@^19.3.1, react-dom@^19.3.1, AREA, CATALOGUE, COPILOT, fetchMock, go() (+12 more)

### Community 20 - "ReportBody.tsx"
Cohesion: 0.26
Nodes (16): AssetDetail(), describe(), Comparison(), LABELS, ProvenanceBadge(), Replay(), StepImpacts(), inr() (+8 more)

### Community 21 - "Documentation Index"
Cohesion: 0.19
Nodes (20): load(), metric(), post(), request(), run(), test_active_hazards_follow_the_inputs(), test_air_quality_changes_indicators_only(), test_ambulance_route_before_and_after() (+12 more)

### Community 22 - "with"
Cohesion: 0.10
Nodes (22): run, defaults, runs-on, steps, jobs, frontend, python, name (+14 more)

### Community 23 - "network_from_graph"
Cohesion: 0.12
Nodes (12): network_from_graph(), test_adapter_accepts_a_road_link_declared_in_either_direction(), test_adapter_defaults_capacity_and_storage_when_absent(), test_adapter_reads_the_layers_and_the_chain(), test_catchment_inflow_equals_total_runoff_on_a_single_chained_system(), test_mass_balance_holds_for_every_drain(), test_mass_balance_holds_for_the_whole_catchment(), test_mass_balance_with_a_collapsed_drain() (+4 more)

### Community 24 - "Test Package Marker"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 25 - "Simulate API Contract"
Cohesion: 0.12
Nodes (14): is_heat_sensitive(), test_a_falsey_marker_never_enables_the_heat_rule(), test_a_missing_marker_is_not_heat_sensitive(), test_a_non_numeric_rainfall_depth_is_rejected(), test_an_unreadable_marker_is_not_treated_as_an_opt_in(), test_documented_false_spellings_disable_the_marker(), test_documented_true_spellings_enable_the_marker(), test_evaluate_heat_rejects_a_bad_network() (+6 more)

### Community 26 - "Agent Workflow Doc"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 27 - "Architecture Decisions"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 28 - "Team Roles Doc"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 29 - "Data Provenance Doc"
Cohesion: 0.24
Nodes (17): askCopilot(), call(), copilotStatus(), getCatalogue(), looksComplete(), mockCatalogue(), post(), savedExample() (+9 more)

### Community 30 - "context.py"
Cohesion: 0.16
Nodes (7): build_context(), Context, _given(), _plan(), run_sensitivity(), record(), main()

### Community 31 - "record_demo.py"
Cohesion: 0.16
Nodes (6): as_json(), page(), record(), request_for(), _section(), _table()

### Community 32 - "hot_still_day.json"
Cohesion: 0.11
Nodes (17): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, inputs, limitations (+9 more)

### Community 33 - "Simulator.tsx"
Cohesion: 0.18
Nodes (13): Props, THRESHOLDS, applyPreset(), BOUNDS, buildRequest(), validate(), check(), FACILITY_TYPES (+5 more)

### Community 34 - "types.ts"
Cohesion: 0.12
Nodes (16): Accessibility, AssetKind, CascadeEvent, ChokePoint, Defaults, Dependency, Drainage, DrainOutput (+8 more)

### Community 35 - "models.py"
Cohesion: 0.19
Nodes (7): CopilotRequest, Drainage, Rainfall, RepairHours, SimulateRequest, _Strict, Thresholds

### Community 36 - "src/App.tsx"
Cohesion: 0.19
Nodes (9): App(), fromHash(), ModuleId, MODULES, bannerText(), Limitations(), Props, Report() (+1 more)

### Community 37 - "HazardResult"
Cohesion: 0.15
Nodes (5): blocked_roads(), DrainResult, HazardResult, road_overflow_volume(), test_road_blocking_uses_the_config_overflow_threshold()

### Community 38 - "json"
Cohesion: 0.19
Nodes (8): body(), corridor(), test_every_source_is_recorded_in_the_manifest(), test_only_positions_names_and_road_connectivity_are_marked_real(), test_the_api_runs_it_without_calling_it_synthetic(), test_the_road_network_is_a_tree_with_no_invented_loops(), write(), test_nothing_is_claimed_as_real_geometry()

### Community 39 - "ambulance_route"
Cohesion: 0.19
Nodes (15): accessibility, after, baseline, ambulance_route, blocked_roads, facilities, blocked_on_usual_route, from (+7 more)

### Community 40 - "ambulance_route"
Cohesion: 0.19
Nodes (15): accessibility, after, baseline, ambulance_route, blocked_roads, facilities, blocked_on_usual_route, from (+7 more)

### Community 41 - "ambulance_route"
Cohesion: 0.19
Nodes (15): accessibility, after, baseline, ambulance_route, blocked_roads, facilities, blocked_on_usual_route, from (+7 more)

### Community 42 - "ambulance_route"
Cohesion: 0.19
Nodes (15): accessibility, after, baseline, ambulance_route, blocked_roads, facilities, blocked_on_usual_route, from (+7 more)

### Community 43 - "Asset"
Cohesion: 0.24
Nodes (12): Props, FILL, positions(), Props, CorridorView(), Props, Shape(), Props (+4 more)

### Community 44 - "Dashboard.tsx"
Cohesion: 0.22
Nodes (11): CorridorMap(), Dashboard(), LEGEND, TILES, activeHazards(), HAZARDS, metric(), Simulator() (+3 more)

### Community 45 - "AreaSimulation.tsx"
Cohesion: 0.22
Nodes (11): AreaSimulation(), Layer, modelledBuildings(), Point, pointsFor(), Props, stateColor(), stateRank() (+3 more)

### Community 46 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, jsx, lib, module, moduleResolution, noEmit, resolveJsonModule, skipLibCheck (+4 more)

### Community 47 - "Hazard"
Cohesion: 0.28
Nodes (5): Hazard, test_explicit_intensity_overrides_depth_derived_intensity(), test_hazard_derives_intensity_from_depth_and_duration(), test_hazard_dict_exposes_resolved_values(), test_invalid_duration_is_rejected()

### Community 48 - "after"
Cohesion: 0.18
Nodes (11): crew_hours, items, longest_hours, time_factor, crew_hours, items, longest_hours, time_factor (+3 more)

### Community 49 - "after"
Cohesion: 0.18
Nodes (11): crew_hours, items, longest_hours, time_factor, crew_hours, items, longest_hours, time_factor (+3 more)

### Community 50 - "after"
Cohesion: 0.18
Nodes (11): crew_hours, items, longest_hours, time_factor, crew_hours, items, longest_hours, time_factor (+3 more)

### Community 51 - "request"
Cohesion: 0.18
Nodes (11): duration_hours, rain_depth_mm, source_class, request, aqi, area_id, budget_inr, preset (+3 more)

### Community 52 - "after"
Cohesion: 0.18
Nodes (11): crew_hours, items, longest_hours, time_factor, crew_hours, items, longest_hours, time_factor (+3 more)

### Community 53 - "after"
Cohesion: 0.22
Nodes (9): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, drainage (+1 more)

### Community 54 - "after"
Cohesion: 0.22
Nodes (9): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, drainage (+1 more)

### Community 55 - "after"
Cohesion: 0.22
Nodes (9): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, drainage (+1 more)

### Community 56 - "after"
Cohesion: 0.22
Nodes (9): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, drainage (+1 more)

### Community 57 - "request"
Cohesion: 0.22
Nodes (9): duration_hours, rain_depth_mm, source_class, request, area_id, budget_inr, preset, rainfall (+1 more)

### Community 58 - "baseline"
Cohesion: 0.25
Nodes (8): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, baseline

### Community 59 - "rainfall"
Cohesion: 0.25
Nodes (8): duration_hours, rain_depth_mm, runoff_coefficient, source_class, request, area_id, budget_inr, rainfall

### Community 60 - "baseline"
Cohesion: 0.25
Nodes (8): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, baseline

### Community 61 - "request"
Cohesion: 0.25
Nodes (8): duration_hours, rain_depth_mm, source_class, request, area_id, budget_inr, preset, rainfall

### Community 62 - "air_quality"
Cohesion: 0.25
Nodes (8): aqi, band, band_source, clinic_demand_factor, clinics, repair_time_factor, indicators, air_quality

### Community 63 - "baseline"
Cohesion: 0.25
Nodes (8): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, baseline

### Community 64 - "baseline"
Cohesion: 0.25
Nodes (8): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, baseline

### Community 65 - "task.md"
Cohesion: 0.25
Nodes (7): Acceptance criteria, Assumptions and limitations, Context and dependencies, Inputs and outputs, Objective, Owner / module, Tests and verification

### Community 66 - "pull_request_template.md"
Cohesion: 0.25
Nodes (7): Contract compatibility, Data and engineering honesty, Integration, Ownership / module, Screenshots / sample output, Summary, Validation

### Community 67 - "Bengaluru Data Sources and Data-Readiness Procedure"
Cohesion: 0.29
Nodes (6): Area selection gate, Bengaluru Data Sources and Data-Readiness Procedure, Candidate sources to verify, Do not select the study area by reputation alone, Rainfall resolution warning, Required manifest

### Community 68 - "bug_report.md"
Cohesion: 0.29
Nodes (6): Environment, Expected behaviour, Logs or screenshots, Relevant assumptions or provenance, Steps to reproduce, What happened?

### Community 69 - "RetrofitIQ finishing work — progress"
Cohesion: 0.29
Nodes (6): Checklist, Decisions and assumptions, Latest test results, Next step, Provenance mapping, RetrofitIQ finishing work — progress

### Community 70 - "intervention"
Cohesion: 0.33
Nodes (6): intervention, budget_inr, options, remaining_inr, selection_method, spent_inr

### Community 71 - "intervention"
Cohesion: 0.33
Nodes (6): intervention, budget_inr, options, remaining_inr, selection_method, spent_inr

### Community 72 - "intervention"
Cohesion: 0.33
Nodes (6): intervention, budget_inr, options, remaining_inr, selection_method, spent_inr

### Community 73 - "intervention"
Cohesion: 0.33
Nodes (6): intervention, budget_inr, options, remaining_inr, selection_method, spent_inr

### Community 74 - "manifest.json"
Cohesion: 0.40
Nodes (4): area_id, assumed_attributes_synthetic_flag, bbox_south_west_north_east, sources

### Community 75 - "Applying the RetrofitIQ bootstrap package"
Cohesion: 0.50
Nodes (3): Applying the RetrofitIQ bootstrap package, Important, Safe application workflow (PowerShell)

### Community 76 - "network"
Cohesion: 0.50
Nodes (4): network, assets, layout, links

### Community 77 - "network"
Cohesion: 0.50
Nodes (4): network, assets, layout, links

### Community 78 - "network"
Cohesion: 0.50
Nodes (4): network, assets, layout, links

### Community 79 - "network"
Cohesion: 0.50
Nodes (4): network, assets, layout, links

### Community 82 - "affected_assets"
Cohesion: 0.67
Nodes (3): affected_assets, after, baseline

### Community 83 - "after"
Cohesion: 0.67
Nodes (3): after, frames, upgrade_ids

### Community 84 - "baseline"
Cohesion: 0.67
Nodes (3): baseline, frames, upgrade_ids

### Community 85 - "cascade_events"
Cohesion: 0.67
Nodes (3): cascade_events, after, baseline

### Community 86 - "affected_assets"
Cohesion: 0.67
Nodes (3): affected_assets, after, baseline

### Community 87 - "after"
Cohesion: 0.67
Nodes (3): after, frames, upgrade_ids

### Community 88 - "baseline"
Cohesion: 0.67
Nodes (3): baseline, frames, upgrade_ids

### Community 89 - "cascade_events"
Cohesion: 0.67
Nodes (3): cascade_events, after, baseline

### Community 90 - "affected_assets"
Cohesion: 0.67
Nodes (3): affected_assets, after, baseline

### Community 91 - "after"
Cohesion: 0.67
Nodes (3): after, frames, upgrade_ids

### Community 92 - "baseline"
Cohesion: 0.67
Nodes (3): baseline, frames, upgrade_ids

### Community 93 - "cascade_events"
Cohesion: 0.67
Nodes (3): cascade_events, after, baseline

### Community 94 - "affected_assets"
Cohesion: 0.67
Nodes (3): affected_assets, after, baseline

### Community 95 - "after"
Cohesion: 0.67
Nodes (3): after, frames, upgrade_ids

### Community 96 - "baseline"
Cohesion: 0.67
Nodes (3): baseline, frames, upgrade_ids

### Community 97 - "cascade_events"
Cohesion: 0.67
Nodes (3): cascade_events, after, baseline

### Community 98 - "Simulation Engine"
Cohesion: 0.67
Nodes (3): Engineering Methodology, Geospatial Demo Data, Simulation Engine

## Knowledge Gaps
- **20 isolated node(s):** `Backend Requirements`, `Graphify Skill`, `API Contract — RetrofitIQ`, `Agent Workflow`, `Bengaluru Data Sources` (+15 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 778 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `evaluate()` connect `pytest` to `datasets.py`, `Cascade Engine Internals`, `Contracts & Frontend Deps`, `Heat Cascade Integration`, `adaptation_sim.py`, `evaluate_heat`, `Backend API Tests`, `Hazard`, `Simulate API Contract`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Heat` (e.g. with `evaluate()` and `evaluate_heat()`) actually correct?**
  _`Heat` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Backend Requirements`, `Graphify Skill`, `API Contract — RetrofitIQ` to the rest of the system?**
  _20 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.08461131676361713 - nodes in this community are weakly interconnected._
- **Why does `Heat` connect `Backend API Tests` to `pytest`, `Cascade Engine Internals`, `Contracts & Frontend Deps`, `Heat Cascade Integration`, `evaluate_heat`, `Frontend TS Config`, `Simulate API Contract`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `evaluate()` (e.g. with `Hazard` and `.as_dict()`) actually correct?**
  _`evaluate()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Evaluation & Fixtures` be split into smaller, more focused modules?**
  _Cohesion score 0.06502732240437159 - nodes in this community are weakly interconnected._