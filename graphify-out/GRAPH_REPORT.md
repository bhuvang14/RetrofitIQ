# Graph Report - RetrofitIQ  (2026-12-17)

## Corpus Check
- 134 files · ~96,092 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1720 nodes · 3433 edges · 119 communities (99 shown, 20 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 85 edges (avg confidence: 0.91)
- Token cost: 27,243 input · 6,360 output

## Graph Freshness
- Built from commit: `40fd6edf`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- pytest
- Cascade Evaluation & Fixtures
- networkx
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
- City3D.tsx
- Backend Request Models
- App.test.tsx
- ReportBody.tsx
- Documentation Index
- with
- App.tsx
- Test Package Marker
- datasets.py
- Agent Workflow Doc
- Architecture Decisions
- Team Roles Doc
- Data Provenance Doc
- context.py
- record_demo.py
- hot_still_day.json
- simulate.py
- types.ts
- copilot.py
- loader.py
- hazard_model.py
- json
- ambulance_route
- ambulance_route
- ambulance_route
- ambulance_route
- Asset
- Dashboard.tsx
- AdaptationOverview.tsx
- compilerOptions
- heat_states_from_graph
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
- validate_heat_config
- RetrofitIQ README
- Data Provenance Register
- Simulation Engine Requirements
- test_hazard_model.py
- Map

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
- `_koramangala()` --calls--> `load_upgrades()`  [EXTRACTED]
  backend/app/datasets.py → geospatial/loader.py
- `_koramangala_real()` --calls--> `load_upgrades()`  [EXTRACTED]
  backend/app/datasets.py → geospatial/loader.py
- `build_graph()` --calls--> `load_corridor()`  [EXTRACTED]
  backend/app/datasets.py → geospatial/loader.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Documentation Stack** — agents, project_context, docs_architecture, docs_engineering_methodology, docs_decisions, docs_agent_workflow [INFERRED 1.00]
- **RetrofitIQ End-to-End Flow** — frontend_src_main, docs_end_to_end__ref__backend_app_main, docs_end_to_end__ref__simulation_engine [INFERRED 1.00]

## Communities (119 total, 20 thin omitted)

### Community 0 - "pytest"
Cohesion: 0.08
Nodes (40): cascade_scores(), evaluate(), base_graph(), graph_with_a_blocked_road(), graph_with_empty_roads(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm(), test_blocking_the_hospital_spur_reaches_the_hospital_too() (+32 more)

### Community 1 - "Cascade Evaluation & Fixtures"
Cohesion: 0.09
Nodes (25): ask(), _converse(), _figures(), _lost(), _matches(), _reply(), _summary(), Tools (+17 more)

### Community 2 - "networkx"
Cohesion: 0.16
Nodes (14): build_graph(), load_corridor(), storm(), test_bad_or_missing_provenance_is_rejected(), test_bad_upgrade_catalogue_is_rejected(), test_end_to_end_run_is_deterministic_and_leaves_the_graph_alone(), test_every_value_has_a_provenance_class(), test_exact_size_and_layers() (+6 more)

### Community 3 - "Cascade Engine Internals"
Cohesion: 0.08
Nodes (25): _baseline_risk(), _run(), CascadeResult, _center_of(), _default_entry(), _direct_service_loss(), _edge_segments(), _facility_drain() (+17 more)

### Community 4 - "Contracts & Frontend Deps"
Cohesion: 0.08
Nodes (22): _effective_temperature(), heat_capacity_factor(), heat_state(), test_capacity_factor_is_monotonic_and_hits_the_configured_bounds(), test_capacity_factor_never_increases_with_temperature(), test_capacity_is_reduced_by_the_derating_factor(), test_crossing_the_stress_threshold_marks_the_asset_stressed(), test_extreme_temperatures_do_not_exceed_the_capacity_bounds() (+14 more)

### Community 5 - "Heat Cascade Integration"
Cohesion: 0.09
Nodes (28): air_quality_indicators(), aqi_band(), evaluate_scenario(), _finite(), Scenario, ScenarioResult, wind_effects(), WindEffects (+20 more)

### Community 6 - "Heat Model Evaluation"
Cohesion: 0.09
Nodes (14): accessibility(), choke_points(), dependencies(), drainage(), events(), finite(), network_of(), recovery() (+6 more)

### Community 7 - "Heat Derating & Tests"
Cohesion: 0.09
Nodes (28): Drain, _effective_capacity(), failed_drains_from_graph(), Hazard, _is_protected(), Network, network_from_graph(), route_drainage() (+20 more)

### Community 8 - "adaptation_sim.py"
Cohesion: 0.13
Nodes (24): apply_upgrades(), benefit_per_rupee(), cheapest_first(), _check_budget(), compare_strategies(), _evaluate_plan(), _fits(), _greedy() (+16 more)

### Community 9 - "evaluate_heat"
Cohesion: 0.07
Nodes (32): evaluate_heat(), graph_with_heat_sensitive_power(), test_a_negative_rainfall_depth_is_rejected(), test_a_non_finite_rainfall_depth_is_rejected(), test_a_non_numeric_rainfall_depth_is_rejected(), test_a_true_marker_is_still_recognised_end_to_end(), test_a_valid_exposure_still_overrides_the_ambient_temperature(), test_an_asset_can_override_its_own_exposure() (+24 more)

### Community 10 - "package.json"
Cohesion: 0.05
Nodes (39): dependencies, react@^19.3.1, react-dom@^19.3.1, three@^0.187.0, devDependencies, ajv@^8.20.0, jsdom@^31.3.0, @playwright/test@^1.66.0 (+31 more)

### Community 11 - "properties"
Cohesion: 0.05
Nodes (39): additionalProperties, description, type, description, type, additionalProperties, properties, required (+31 more)

### Community 12 - "OpenCode Agent Config"
Cohesion: 0.16
Nodes (15): along(), build(), nearest_drain(), drain_file(), drain_points(), junction_index(), edge(), inside() (+7 more)

### Community 13 - "FastAPI Backend Routes"
Cohesion: 0.06
Nodes (32): Before you start, Demo script, Recorded Demo Scenarios, Offline fallback, Storyline, Three scripted scenarios, FastAPI App, Simulation Engine (+24 more)

### Community 14 - "Backend API Tests"
Cohesion: 0.09
Nodes (20): evaluate_heat(), Heat, test_a_drain_without_a_capacity_attribute_reports_no_capacity(), test_a_malformed_capacity_on_an_unmarked_asset_is_never_read(), test_a_negative_capacity_is_rejected(), test_a_non_finite_capacity_is_rejected(), test_a_non_numeric_capacity_is_rejected(), test_a_simply_absent_capacity_stays_legal() (+12 more)

### Community 15 - "test_engine_integration.py"
Cohesion: 0.13
Nodes (20): load(), metrics(), request(), run(), test_budget_changes_the_selection(), test_invalid_input_is_rejected(), test_nan_is_rejected(), test_rainfall_changes_the_result() (+12 more)

### Community 16 - "Frontend TS Config"
Cohesion: 0.07
Nodes (20): asset_temperature_c(), _clamp_factor(), _finite_float(), _flag_is_true(), HeatAssetResult, HeatResult, _is_graph_like(), is_heat_sensitive() (+12 more)

### Community 17 - "City3D.tsx"
Cohesion: 0.07
Nodes (42): between(), Building, BUILDINGS, centre(), chain(), City3D(), COLOUR, dispose() (+34 more)

### Community 18 - "Backend Request Models"
Cohesion: 0.11
Nodes (8): areas(), ask_copilot(), _error(), health(), invalid_request(), sensitivity(), simulate(), ScenarioError

### Community 19 - "App.test.tsx"
Cohesion: 0.11
Nodes (12): AREA, CATALOGUE, COPILOT, fetchMock, go(), open(), ready(), SENSITIVITY (+4 more)

### Community 20 - "ReportBody.tsx"
Cohesion: 0.29
Nodes (15): AssetDetail(), describe(), Comparison(), LABELS, ProvenanceBadge(), Replay(), StepImpacts(), inr() (+7 more)

### Community 21 - "Documentation Index"
Cohesion: 0.12
Nodes (26): body(), corridor(), test_every_source_is_recorded_in_the_manifest(), test_only_positions_names_and_road_connectivity_are_marked_real(), test_the_api_runs_it_without_calling_it_synthetic(), test_the_road_network_is_a_tree_with_no_invented_loops(), load(), metric() (+18 more)

### Community 22 - "with"
Cohesion: 0.10
Nodes (22): run, defaults, runs-on, steps, jobs, frontend, python, name (+14 more)

### Community 23 - "App.tsx"
Cohesion: 0.10
Nodes (21): App(), pickScenario(), picture(), renderModule(), City3D, fromHash(), ModuleId, MODULES (+13 more)

### Community 24 - "Test Package Marker"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 25 - "datasets.py"
Cohesion: 0.12
Nodes (8): _attributes(), Dataset, _fixture(), _koramangala(), _koramangala_real(), build_graph(), _load_engine_fixtures(), _schematic()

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
Cohesion: 0.29
Nodes (4): _plan(), run_sensitivity(), record(), main()

### Community 31 - "record_demo.py"
Cohesion: 0.13
Nodes (7): write(), as_json(), page(), record(), request_for(), _section(), _table()

### Community 32 - "hot_still_day.json"
Cohesion: 0.11
Nodes (17): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, inputs, limitations (+9 more)

### Community 33 - "simulate.py"
Cohesion: 0.13
Nodes (8): build_context(), Context, _given(), _source_hash(), select_upgrades(), Selection, _digest(), _select()

### Community 34 - "types.ts"
Cohesion: 0.09
Nodes (31): Props, Props, Props, THRESHOLDS, applyPreset(), BOUNDS, FACILITY_TYPES, Form (+23 more)

### Community 35 - "copilot.py"
Cohesion: 0.09
Nodes (14): CopilotUnavailable, make_client(), _schema(), status(), _tool(), _validated(), copilot_status(), CopilotRequest (+6 more)

### Community 36 - "loader.py"
Cohesion: 0.18
Nodes (7): load_network(), load_upgrades(), ProvenanceError, _read_payload(), validate(), validate_upgrades(), test_upgrade_catalogue_loads_and_matches_the_corridor()

### Community 37 - "hazard_model.py"
Cohesion: 0.09
Nodes (10): blocked_roads(), DrainResult, failed_power_nodes(), HazardResult, power_nodes_in_use(), power_states(), road_overflow_volume(), utilised_state() (+2 more)

### Community 38 - "json"
Cohesion: 0.22
Nodes (7): build(), distance_to_line(), in_scene(), main(), mark_neighbours(), xz(), test_zero_capacity_drain_overflows_everything()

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
Cohesion: 0.14
Nodes (18): Props, Box, CorridorMap(), FILL, overlap(), placeLabels(), positions(), Props (+10 more)

### Community 44 - "Dashboard.tsx"
Cohesion: 0.22
Nodes (11): City3D, Dashboard(), LEGEND, TILES, activeHazards(), HAZARDS, metric(), Simulator() (+3 more)

### Community 45 - "AdaptationOverview.tsx"
Cohesion: 0.21
Nodes (13): AdaptationOverview(), Chart(), path(), x(), y(), lakh(), lossOf(), Point (+5 more)

### Community 46 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, jsx, lib, module, moduleResolution, noEmit, resolveJsonModule, skipLibCheck (+4 more)

### Community 47 - "heat_states_from_graph"
Cohesion: 0.25
Nodes (7): heat_states_from_graph(), graph_with_heat_sensitive_facilities(), test_heat_states_from_graph_classifies_only_opted_in_nodes(), test_heat_states_from_graph_handles_none_and_empty_graphs(), test_heat_states_from_graph_honours_an_asset_exposure_override(), test_heat_states_from_graph_is_deterministically_ordered(), test_only_marked_assets_are_classified_by_heat()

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

### Community 112 - "validate_heat_config"
Cohesion: 0.25
Nodes (6): assert_heat_config(), validate_heat_config(), test_invalid_heat_configurations_are_rejected(), test_the_configuration_validator_accepts_the_documented_defaults(), test_the_live_heat_configuration_satisfies_its_invariants(), test_the_validator_reads_the_live_constants_by_default()

### Community 117 - "test_hazard_model.py"
Cohesion: 0.14
Nodes (10): peak_flow_m3s(), runoff_volume_m3(), test_explicit_intensity_overrides_depth_derived_intensity(), test_hazard_derives_intensity_from_depth_and_duration(), test_hazard_dict_exposes_resolved_values(), test_invalid_duration_is_rejected(), test_peak_flow_formula_matches_hand_calculation(), test_runoff_volume_formula_matches_hand_calculation() (+2 more)

## Knowledge Gaps
- **19 isolated node(s):** `Backend Requirements`, `Graphify Skill`, `API Contract — RetrofitIQ`, `Agent Workflow`, `Bengaluru Data Sources` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 782 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Heat` connect `Backend API Tests` to `pytest`, `Cascade Engine Internals`, `Contracts & Frontend Deps`, `hazard_model.py`, `Heat Cascade Integration`, `evaluate_heat`, `heat_states_from_graph`, `Frontend TS Config`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Heat` (e.g. with `evaluate()` and `evaluate_heat()`) actually correct?**
  _`Heat` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Backend Requirements`, `Graphify Skill`, `API Contract — RetrofitIQ` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.08283730158730158 - nodes in this community are weakly interconnected._
- **Why does `evaluate()` connect `pytest` to `networkx`, `Cascade Engine Internals`, `Contracts & Frontend Deps`, `Heat Cascade Integration`, `Heat Derating & Tests`, `adaptation_sim.py`, `evaluate_heat`, `Backend API Tests`, `Frontend TS Config`, `test_hazard_model.py`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `evaluate()` (e.g. with `Hazard` and `.as_dict()`) actually correct?**
  _`evaluate()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Evaluation & Fixtures` be split into smaller, more focused modules?**
  _Cohesion score 0.08888888888888889 - nodes in this community are weakly interconnected._