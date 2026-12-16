# Graph Report - RetrofitIQ  (2026-12-16)

## Corpus Check
- 127 files · ~89,637 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1605 nodes · 3207 edges · 109 communities (97 shown, 12 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 78 edges (avg confidence: 0.91)
- Token cost: 20,210 input · 4,932 output

## Graph Freshness
- Built from commit: `0e19c5ca`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_hazard_model.py
- Cascade Evaluation & Fixtures
- build_corridor.py
- Cascade Engine Internals
- Contracts & Frontend Deps
- Heat Cascade Integration
- Heat Model Evaluation
- Heat Derating & Tests
- json
- Any
- adaptation_sim.py
- Heat Sensitivity Rules
- OpenCode Agent Config
- FastAPI Backend Routes
- Backend API Tests
- run_simulation
- Frontend TS Config
- datasets.py
- Backend Request Models
- test_scenario.py
- simulate.py
- Documentation Index
- RetrofitIQ
- test_scenarios_api.py
- Simulate API Contract
- Agent Workflow Doc
- Architecture Decisions
- Team Roles Doc
- Data Provenance Doc
- properties
- task.md
- pull_request_template.md
- Bengaluru Data Sources and Data-Readiness Procedure
- bug_report.md
- json
- Applying the RetrofitIQ bootstrap package
- Claude Code Instructions — RetrofitIQ
- .claude/CLAUDE.md
- scripts/README.md
- copilot.py
- types.ts
- Dashboard.tsx
- network_from_graph
- with
- ProvenanceBadge
- heat_capacity_factor
- simulate-mock-response.json
- heavy_rain.json
- storm.json
- simulate.ts
- run_sensitivity
- hot_still_day.json
- HazardResult
- ambulance_route
- ambulance_route
- ambulance_route
- ambulance_route
- App.test.tsx
- Hazard
- after
- after
- after
- request
- after
- record_demo.py
- baseline
- after
- after
- baseline
- request
- after
- rainfall
- baseline
- request
- air_quality
- baseline
- after
- RetrofitIQ finishing work — progress
- intervention
- intervention
- intervention
- intervention
- Simulator.tsx
- network
- network
- network
- network
- Report.tsx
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
- dev.sh
- manifest.json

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
- `load_network()` --calls--> `network_from_graph()`  [INFERRED]
  geospatial/loader.py → simulation-engine/src/hazard_model.py
- `_koramangala()` --calls--> `load_upgrades()`  [EXTRACTED]
  backend/app/datasets.py → geospatial/loader.py
- `_koramangala_real()` --calls--> `load_upgrades()`  [EXTRACTED]
  backend/app/datasets.py → geospatial/loader.py
- `build_graph()` --calls--> `load_corridor()`  [EXTRACTED]
  backend/app/datasets.py → geospatial/loader.py
- `test_every_value_has_a_provenance_class()` --calls--> `load_corridor()`  [EXTRACTED]
  simulation-engine/tests/geospatial/test_loader.py → geospatial/loader.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **P0 Vertical Slice Implementation** — frontend_app, backend_app, simulation_engine, geospatial_demo [INFERRED 0.90]
- **Core Documentation Stack** — agents, project_context, status, docs_architecture, docs_engineering_methodology, docs_decisions, docs_team_roles, docs_agent_workflow [INFERRED 1.00]

## Communities (109 total, 12 thin omitted)

### Community 0 - "test_hazard_model.py"
Cohesion: 0.08
Nodes (32): Drain, _effective_capacity(), failed_drains_from_graph(), failed_power_nodes(), Hazard, _is_protected(), Network, peak_flow_m3s() (+24 more)

### Community 1 - "Cascade Evaluation & Fixtures"
Cohesion: 0.08
Nodes (41): cascade_scores(), evaluate(), base_graph(), graph_with_a_blocked_road(), graph_with_empty_roads(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm(), test_blocking_the_hospital_spur_reaches_the_hospital_too() (+33 more)

### Community 2 - "build_corridor.py"
Cohesion: 0.11
Nodes (17): along(), build(), nearest_drain(), drain_file(), drain_points(), junction_index(), edge(), inside() (+9 more)

### Community 3 - "Cascade Engine Internals"
Cohesion: 0.08
Nodes (25): _baseline_risk(), _run(), CascadeResult, _center_of(), _default_entry(), _direct_service_loss(), _edge_segments(), _facility_drain() (+17 more)

### Community 4 - "Contracts & Frontend Deps"
Cohesion: 0.06
Nodes (31): devDependencies, ajv@^8.20.0, jsdom@^31.3.0, @playwright/test@^1.66.0, @testing-library/react@^16.3.3, @types/react@^19.3.4, @types/react-dom@^19.3.0, typescript@^7.0.2 (+23 more)

### Community 5 - "Heat Cascade Integration"
Cohesion: 0.07
Nodes (28): evaluate_heat(), graph_with_heat_sensitive_power(), test_a_negative_rainfall_depth_is_rejected(), test_a_non_finite_rainfall_depth_is_rejected(), test_a_true_marker_is_still_recognised_end_to_end(), test_a_valid_exposure_still_overrides_the_ambient_temperature(), test_an_asset_can_override_its_own_exposure(), test_an_undamaged_run_reports_no_derating_in_either_field() (+20 more)

### Community 6 - "Heat Model Evaluation"
Cohesion: 0.09
Nodes (20): _heat_capacity_overrides(), evaluate_heat(), Heat, test_a_drain_without_a_capacity_attribute_reports_no_capacity(), test_a_malformed_capacity_on_an_unmarked_asset_is_never_read(), test_a_negative_capacity_is_rejected(), test_a_non_finite_capacity_is_rejected(), test_a_non_numeric_capacity_is_rejected() (+12 more)

### Community 7 - "Heat Derating & Tests"
Cohesion: 0.08
Nodes (25): assert_heat_config(), validate_heat_config(), heat_state(), heat_states_from_graph(), graph_with_heat_sensitive_facilities(), test_failure_threshold_classification(), test_heat_states_from_graph_agrees_with_evaluate_heat(), test_heat_states_from_graph_classifies_only_opted_in_nodes() (+17 more)

### Community 8 - "json"
Cohesion: 0.11
Nodes (18): load_corridor(), load_network(), load_upgrades(), ProvenanceError, _read_payload(), validate(), validate_upgrades(), storm() (+10 more)

### Community 9 - "Any"
Cohesion: 0.12
Nodes (10): asset_temperature_c(), _clamp_factor(), _finite_float(), _flag_is_true(), HeatAssetResult, HeatResult, _is_graph_like(), _is_upgraded() (+2 more)

### Community 10 - "adaptation_sim.py"
Cohesion: 0.13
Nodes (24): apply_upgrades(), benefit_per_rupee(), cheapest_first(), _check_budget(), compare_strategies(), _evaluate_plan(), _fits(), _greedy() (+16 more)

### Community 11 - "Heat Sensitivity Rules"
Cohesion: 0.12
Nodes (14): is_heat_sensitive(), test_a_falsey_marker_never_enables_the_heat_rule(), test_a_missing_marker_is_not_heat_sensitive(), test_a_non_numeric_rainfall_depth_is_rejected(), test_an_unreadable_marker_is_not_treated_as_an_opt_in(), test_documented_false_spellings_disable_the_marker(), test_documented_true_spellings_enable_the_marker(), test_evaluate_heat_rejects_a_bad_network() (+6 more)

### Community 12 - "OpenCode Agent Config"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 13 - "FastAPI Backend Routes"
Cohesion: 0.10
Nodes (8): areas(), ask_copilot(), _error(), health(), invalid_request(), sensitivity(), simulate(), ScenarioError

### Community 14 - "Backend API Tests"
Cohesion: 0.13
Nodes (20): load(), metrics(), request(), run(), test_budget_changes_the_selection(), test_invalid_input_is_rejected(), test_nan_is_rejected(), test_rainfall_changes_the_result() (+12 more)

### Community 15 - "run_simulation"
Cohesion: 0.09
Nodes (14): accessibility(), choke_points(), dependencies(), drainage(), events(), finite(), network_of(), recovery() (+6 more)

### Community 16 - "Frontend TS Config"
Cohesion: 0.15
Nodes (12): compilerOptions, jsx, lib, module, moduleResolution, noEmit, resolveJsonModule, skipLibCheck (+4 more)

### Community 17 - "datasets.py"
Cohesion: 0.13
Nodes (8): _attributes(), Dataset, _fixture(), _koramangala(), _koramangala_real(), build_graph(), _load_engine_fixtures(), _schematic()

### Community 18 - "Backend Request Models"
Cohesion: 0.16
Nodes (8): CopilotRequest, Drainage, Rainfall, RepairHours, SimulateRequest, _Strict, Thresholds, write()

### Community 19 - "test_scenario.py"
Cohesion: 0.09
Nodes (28): air_quality_indicators(), aqi_band(), evaluate_scenario(), _finite(), Scenario, ScenarioResult, wind_effects(), WindEffects (+20 more)

### Community 20 - "simulate.py"
Cohesion: 0.12
Nodes (8): build_context(), Context, _given(), _source_hash(), select_upgrades(), Selection, _digest(), _select()

### Community 21 - "Documentation Index"
Cohesion: 0.33
Nodes (6): FastAPI Backend, API Contract, Engineering Methodology, React Frontend, Geospatial Demo Data, Simulation Engine

### Community 22 - "RetrofitIQ"
Cohesion: 0.07
Nodes (27): Architecture, Before you start, Demo script, Offline fallback, Storyline, Three scripted scenarios, Datasets, Endpoints (+19 more)

### Community 23 - "test_scenarios_api.py"
Cohesion: 0.19
Nodes (20): load(), metric(), post(), request(), run(), test_active_hazards_follow_the_inputs(), test_air_quality_changes_indicators_only(), test_ambulance_route_before_and_after() (+12 more)

### Community 30 - "properties"
Cohesion: 0.05
Nodes (39): additionalProperties, description, type, description, type, additionalProperties, properties, required (+31 more)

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

### Community 35 - "json"
Cohesion: 0.16
Nodes (9): build_graph(), body(), corridor(), test_every_source_is_recorded_in_the_manifest(), test_only_positions_names_and_road_connectivity_are_marked_real(), test_the_api_runs_it_without_calling_it_synthetic(), test_the_road_network_is_a_tree_with_no_invented_loops(), as_json() (+1 more)

### Community 36 - "Applying the RetrofitIQ bootstrap package"
Cohesion: 0.50
Nodes (3): Applying the RetrofitIQ bootstrap package, Important, Safe application workflow (PowerShell)

### Community 40 - "copilot.py"
Cohesion: 0.07
Nodes (32): ask(), _converse(), CopilotUnavailable, _figures(), _lost(), make_client(), _matches(), _reply() (+24 more)

### Community 41 - "types.ts"
Cohesion: 0.10
Nodes (28): Props, FILL, Props, CorridorView(), Props, Shape(), Props, Props (+20 more)

### Community 42 - "Dashboard.tsx"
Cohesion: 0.21
Nodes (12): CorridorMap(), positions(), Dashboard(), LEGEND, TILES, activeHazards(), HAZARDS, metric() (+4 more)

### Community 43 - "network_from_graph"
Cohesion: 0.18
Nodes (7): network_from_graph(), test_adapter_accepts_a_road_link_declared_in_either_direction(), test_adapter_defaults_capacity_and_storage_when_absent(), test_adapter_reads_the_layers_and_the_chain(), test_mass_balance_holds_for_every_drain(), test_mass_balance_holds_for_the_whole_catchment(), test_storage_limit_is_never_exceeded()

### Community 44 - "with"
Cohesion: 0.10
Nodes (22): run, defaults, runs-on, steps, jobs, frontend, python, name (+14 more)

### Community 45 - "ProvenanceBadge"
Cohesion: 0.24
Nodes (18): AssetDetail(), describe(), Comparison(), LABELS, ProvenanceBadge(), Replay(), StepImpacts(), inr() (+10 more)

### Community 46 - "heat_capacity_factor"
Cohesion: 0.12
Nodes (11): _effective_temperature(), heat_capacity_factor(), test_capacity_factor_is_monotonic_and_hits_the_configured_bounds(), test_capacity_factor_never_increases_with_temperature(), test_capacity_is_reduced_by_the_derating_factor(), test_crossing_the_stress_threshold_marks_the_asset_stressed(), test_extreme_temperatures_do_not_exceed_the_capacity_bounds(), test_failure_boundary_sits_exactly_where_the_load_is_reached() (+3 more)

### Community 47 - "simulate-mock-response.json"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 48 - "heavy_rain.json"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 49 - "storm.json"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 50 - "simulate.ts"
Cohesion: 0.21
Nodes (19): askCopilot(), call(), copilotStatus(), getCatalogue(), looksComplete(), mockCatalogue(), post(), savedExample() (+11 more)

### Community 51 - "run_sensitivity"
Cohesion: 0.32
Nodes (4): _plan(), run_sensitivity(), record(), main()

### Community 52 - "hot_still_day.json"
Cohesion: 0.11
Nodes (17): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, inputs, limitations (+9 more)

### Community 53 - "HazardResult"
Cohesion: 0.15
Nodes (5): blocked_roads(), DrainResult, HazardResult, road_overflow_volume(), test_road_blocking_uses_the_config_overflow_threshold()

### Community 54 - "ambulance_route"
Cohesion: 0.19
Nodes (15): accessibility, after, baseline, ambulance_route, blocked_roads, facilities, blocked_on_usual_route, from (+7 more)

### Community 55 - "ambulance_route"
Cohesion: 0.19
Nodes (15): accessibility, after, baseline, ambulance_route, blocked_roads, facilities, blocked_on_usual_route, from (+7 more)

### Community 56 - "ambulance_route"
Cohesion: 0.19
Nodes (15): accessibility, after, baseline, ambulance_route, blocked_roads, facilities, blocked_on_usual_route, from (+7 more)

### Community 57 - "ambulance_route"
Cohesion: 0.19
Nodes (15): accessibility, after, baseline, ambulance_route, blocked_roads, facilities, blocked_on_usual_route, from (+7 more)

### Community 58 - "App.test.tsx"
Cohesion: 0.12
Nodes (14): App(), fromHash(), AREA, CATALOGUE, COPILOT, fetchMock, go(), open() (+6 more)

### Community 59 - "Hazard"
Cohesion: 0.24
Nodes (4): test_explicit_intensity_overrides_depth_derived_intensity(), test_hazard_derives_intensity_from_depth_and_duration(), test_hazard_dict_exposes_resolved_values(), test_invalid_duration_is_rejected()

### Community 60 - "after"
Cohesion: 0.18
Nodes (11): crew_hours, items, longest_hours, time_factor, crew_hours, items, longest_hours, time_factor (+3 more)

### Community 61 - "after"
Cohesion: 0.18
Nodes (11): crew_hours, items, longest_hours, time_factor, crew_hours, items, longest_hours, time_factor (+3 more)

### Community 62 - "after"
Cohesion: 0.18
Nodes (11): crew_hours, items, longest_hours, time_factor, crew_hours, items, longest_hours, time_factor (+3 more)

### Community 63 - "request"
Cohesion: 0.18
Nodes (11): duration_hours, rain_depth_mm, source_class, request, aqi, area_id, budget_inr, preset (+3 more)

### Community 64 - "after"
Cohesion: 0.18
Nodes (11): crew_hours, items, longest_hours, time_factor, crew_hours, items, longest_hours, time_factor (+3 more)

### Community 65 - "record_demo.py"
Cohesion: 0.17
Nodes (5): page(), record(), request_for(), _section(), _table()

### Community 66 - "baseline"
Cohesion: 0.22
Nodes (9): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, drainage (+1 more)

### Community 67 - "after"
Cohesion: 0.22
Nodes (9): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, drainage (+1 more)

### Community 68 - "after"
Cohesion: 0.22
Nodes (9): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, drainage (+1 more)

### Community 69 - "baseline"
Cohesion: 0.22
Nodes (9): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, drainage (+1 more)

### Community 70 - "request"
Cohesion: 0.22
Nodes (9): duration_hours, rain_depth_mm, source_class, request, area_id, budget_inr, preset, rainfall (+1 more)

### Community 71 - "after"
Cohesion: 0.25
Nodes (8): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, after

### Community 72 - "rainfall"
Cohesion: 0.25
Nodes (8): duration_hours, rain_depth_mm, runoff_coefficient, source_class, request, area_id, budget_inr, rainfall

### Community 73 - "baseline"
Cohesion: 0.25
Nodes (8): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, baseline

### Community 74 - "request"
Cohesion: 0.25
Nodes (8): duration_hours, rain_depth_mm, source_class, request, area_id, budget_inr, preset, rainfall

### Community 75 - "air_quality"
Cohesion: 0.25
Nodes (8): aqi, band, band_source, clinic_demand_factor, clinics, repair_time_factor, indicators, air_quality

### Community 76 - "baseline"
Cohesion: 0.25
Nodes (8): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, baseline

### Community 77 - "after"
Cohesion: 0.25
Nodes (8): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, after

### Community 78 - "RetrofitIQ finishing work — progress"
Cohesion: 0.29
Nodes (6): Checklist, Decisions and assumptions, Latest test results, Next step, Provenance mapping, RetrofitIQ finishing work — progress

### Community 79 - "intervention"
Cohesion: 0.33
Nodes (6): intervention, budget_inr, options, remaining_inr, selection_method, spent_inr

### Community 80 - "intervention"
Cohesion: 0.33
Nodes (6): intervention, budget_inr, options, remaining_inr, selection_method, spent_inr

### Community 81 - "intervention"
Cohesion: 0.33
Nodes (6): intervention, budget_inr, options, remaining_inr, selection_method, spent_inr

### Community 82 - "intervention"
Cohesion: 0.33
Nodes (6): intervention, budget_inr, options, remaining_inr, selection_method, spent_inr

### Community 83 - "Simulator.tsx"
Cohesion: 0.16
Nodes (15): Props, THRESHOLDS, applyPreset(), BOUNDS, buildRequest(), validate(), check(), FACILITY_TYPES (+7 more)

### Community 84 - "network"
Cohesion: 0.50
Nodes (4): network, assets, layout, links

### Community 85 - "network"
Cohesion: 0.50
Nodes (4): network, assets, layout, links

### Community 86 - "network"
Cohesion: 0.50
Nodes (4): network, assets, layout, links

### Community 87 - "network"
Cohesion: 0.50
Nodes (4): network, assets, layout, links

### Community 88 - "Report.tsx"
Cohesion: 0.23
Nodes (9): dependencies, react@^19.3.1, react-dom@^19.3.1, Report(), download(), reportHtml(), ReportBody(), react (+1 more)

### Community 89 - "affected_assets"
Cohesion: 0.67
Nodes (3): affected_assets, after, baseline

### Community 90 - "after"
Cohesion: 0.67
Nodes (3): after, frames, upgrade_ids

### Community 91 - "baseline"
Cohesion: 0.67
Nodes (3): baseline, frames, upgrade_ids

### Community 92 - "cascade_events"
Cohesion: 0.67
Nodes (3): cascade_events, after, baseline

### Community 93 - "affected_assets"
Cohesion: 0.67
Nodes (3): affected_assets, after, baseline

### Community 94 - "after"
Cohesion: 0.67
Nodes (3): after, frames, upgrade_ids

### Community 95 - "baseline"
Cohesion: 0.67
Nodes (3): baseline, frames, upgrade_ids

### Community 96 - "cascade_events"
Cohesion: 0.67
Nodes (3): cascade_events, after, baseline

### Community 97 - "affected_assets"
Cohesion: 0.67
Nodes (3): affected_assets, after, baseline

### Community 98 - "after"
Cohesion: 0.67
Nodes (3): after, frames, upgrade_ids

### Community 99 - "baseline"
Cohesion: 0.67
Nodes (3): baseline, frames, upgrade_ids

### Community 100 - "cascade_events"
Cohesion: 0.67
Nodes (3): cascade_events, after, baseline

### Community 101 - "affected_assets"
Cohesion: 0.67
Nodes (3): affected_assets, after, baseline

### Community 102 - "after"
Cohesion: 0.67
Nodes (3): after, frames, upgrade_ids

### Community 103 - "baseline"
Cohesion: 0.67
Nodes (3): baseline, frames, upgrade_ids

### Community 104 - "cascade_events"
Cohesion: 0.67
Nodes (3): cascade_events, after, baseline

### Community 107 - "manifest.json"
Cohesion: 0.40
Nodes (4): area_id, assumed_attributes_synthetic_flag, bbox_south_west_north_east, sources

## Knowledge Gaps
- **8 isolated node(s):** `React Frontend`, `Geospatial Demo Data`, `Engineering Methodology`, `Simulate API Contract`, `Agent Workflow` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 740 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `evaluate()` connect `Cascade Evaluation & Fixtures` to `test_hazard_model.py`, `Cascade Engine Internals`, `Heat Cascade Integration`, `Heat Model Evaluation`, `Heat Derating & Tests`, `json`, `adaptation_sim.py`, `Heat Sensitivity Rules`, `test_scenario.py`, `Hazard`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Heat` (e.g. with `evaluate()` and `evaluate_heat()`) actually correct?**
  _`Heat` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `React Frontend`, `Geospatial Demo Data`, `Engineering Methodology` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_hazard_model.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07923497267759563 - nodes in this community are weakly interconnected._
- **Why does `base_graph()` connect `Cascade Evaluation & Fixtures` to `test_hazard_model.py`, `json`, `Heat Cascade Integration`, `Heat Model Evaluation`, `Heat Derating & Tests`, `network_from_graph`, `HazardResult`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `evaluate()` (e.g. with `Hazard` and `.as_dict()`) actually correct?**
  _`evaluate()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Evaluation & Fixtures` be split into smaller, more focused modules?**
  _Cohesion score 0.08448540706605223 - nodes in this community are weakly interconnected._