# Graph Report - RetrofitIQ  (2026-12-16)

## Corpus Check
- 122 files · ~85,135 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1548 nodes · 3089 edges · 107 communities (96 shown, 11 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 75 edges (avg confidence: 0.91)
- Token cost: 20,210 input · 4,932 output

## Graph Freshness
- Built from commit: `9f2f4568`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_hazard_model.py
- Cascade Evaluation & Fixtures
- Dependencies.tsx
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
- validate_heat_config
- Applying the RetrofitIQ bootstrap package
- Claude Code Instructions — RetrofitIQ
- .claude/CLAUDE.md
- scripts/README.md
- copilot.py
- types.ts
- App.tsx
- route_drainage
- with
- ProvenanceBadge
- heat_model.py
- simulate-mock-response.json
- heavy_rain.json
- storm.json
- simulate.ts
- context.py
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
- make_client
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
- buildRequest
- network
- network
- network
- network
- react-dom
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
- `test_every_value_has_a_provenance_class()` --calls--> `load_corridor()`  [EXTRACTED]
  simulation-engine/tests/geospatial/test_loader.py → geospatial/loader.py
- `test_exact_size_and_layers()` --calls--> `load_corridor()`  [EXTRACTED]
  simulation-engine/tests/geospatial/test_loader.py → geospatial/loader.py
- `test_required_attributes()` --calls--> `load_corridor()`  [EXTRACTED]
  simulation-engine/tests/geospatial/test_loader.py → geospatial/loader.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **P0 Vertical Slice Implementation** — frontend_app, backend_app, simulation_engine, geospatial_demo [INFERRED 0.90]
- **Core Documentation Stack** — agents, project_context, status, docs_architecture, docs_engineering_methodology, docs_decisions, docs_team_roles, docs_agent_workflow [INFERRED 1.00]

## Communities (107 total, 11 thin omitted)

### Community 0 - "test_hazard_model.py"
Cohesion: 0.09
Nodes (24): Drain, _effective_capacity(), failed_drains_from_graph(), failed_power_nodes(), _is_protected(), Network, peak_flow_m3s(), power_nodes_in_use() (+16 more)

### Community 1 - "Cascade Evaluation & Fixtures"
Cohesion: 0.08
Nodes (41): cascade_scores(), evaluate(), base_graph(), graph_with_a_blocked_road(), graph_with_empty_roads(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm(), test_blocking_the_hospital_spur_reaches_the_hospital_too() (+33 more)

### Community 2 - "Dependencies.tsx"
Cohesion: 0.17
Nodes (18): AssetDetail(), describe(), Props, FILL, Props, CorridorView(), Props, Shape() (+10 more)

### Community 3 - "Cascade Engine Internals"
Cohesion: 0.08
Nodes (24): _baseline_risk(), _run(), _center_of(), _default_entry(), _direct_service_loss(), _edge_segments(), _facility_drain(), _facility_power() (+16 more)

### Community 4 - "Contracts & Frontend Deps"
Cohesion: 0.06
Nodes (31): devDependencies, ajv@^8.20.0, jsdom@^31.3.0, @playwright/test@^1.66.0, @testing-library/react@^16.3.3, @types/react@^19.3.4, @types/react-dom@^19.3.0, typescript@^7.0.2 (+23 more)

### Community 5 - "Heat Cascade Integration"
Cohesion: 0.07
Nodes (28): evaluate_heat(), graph_with_heat_sensitive_power(), test_a_negative_rainfall_depth_is_rejected(), test_a_non_finite_rainfall_depth_is_rejected(), test_a_true_marker_is_still_recognised_end_to_end(), test_a_valid_exposure_still_overrides_the_ambient_temperature(), test_an_asset_can_override_its_own_exposure(), test_an_undamaged_run_reports_no_derating_in_either_field() (+20 more)

### Community 6 - "Heat Model Evaluation"
Cohesion: 0.11
Nodes (18): evaluate_heat(), Heat, test_a_drain_without_a_capacity_attribute_reports_no_capacity(), test_a_malformed_capacity_on_an_unmarked_asset_is_never_read(), test_a_negative_capacity_is_rejected(), test_a_non_finite_capacity_is_rejected(), test_a_non_numeric_capacity_is_rejected(), test_a_simply_absent_capacity_stays_legal() (+10 more)

### Community 7 - "Heat Derating & Tests"
Cohesion: 0.08
Nodes (23): heat_capacity_factor(), heat_state(), test_capacity_factor_is_monotonic_and_hits_the_configured_bounds(), test_capacity_factor_never_increases_with_temperature(), test_capacity_is_reduced_by_the_derating_factor(), test_crossing_the_stress_threshold_marks_the_asset_stressed(), test_extreme_temperatures_do_not_exceed_the_capacity_bounds(), test_failure_boundary_sits_exactly_where_the_load_is_reached() (+15 more)

### Community 8 - "json"
Cohesion: 0.10
Nodes (21): build_graph(), load_corridor(), load_network(), load_upgrades(), ProvenanceError, _read_payload(), validate(), validate_upgrades() (+13 more)

### Community 9 - "Any"
Cohesion: 0.09
Nodes (13): asset_temperature_c(), heat_states_from_graph(), HeatAssetResult, HeatResult, _is_graph_like(), _is_upgraded(), graph_with_heat_sensitive_facilities(), test_asset_temperature_defaults_to_the_ambient_value() (+5 more)

### Community 10 - "adaptation_sim.py"
Cohesion: 0.13
Nodes (24): apply_upgrades(), benefit_per_rupee(), cheapest_first(), _check_budget(), compare_strategies(), _evaluate_plan(), _fits(), _greedy() (+16 more)

### Community 11 - "Heat Sensitivity Rules"
Cohesion: 0.11
Nodes (15): _flag_is_true(), is_heat_sensitive(), test_a_falsey_marker_never_enables_the_heat_rule(), test_a_missing_marker_is_not_heat_sensitive(), test_a_non_numeric_rainfall_depth_is_rejected(), test_an_unreadable_marker_is_not_treated_as_an_opt_in(), test_documented_false_spellings_disable_the_marker(), test_documented_true_spellings_enable_the_marker() (+7 more)

### Community 12 - "OpenCode Agent Config"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 13 - "FastAPI Backend Routes"
Cohesion: 0.13
Nodes (6): ask_copilot(), _error(), invalid_request(), sensitivity(), simulate(), ScenarioError

### Community 14 - "Backend API Tests"
Cohesion: 0.08
Nodes (35): ask(), load(), metrics(), request(), run(), test_budget_changes_the_selection(), test_invalid_input_is_rejected(), test_nan_is_rejected() (+27 more)

### Community 15 - "run_simulation"
Cohesion: 0.10
Nodes (13): accessibility(), choke_points(), dependencies(), drainage(), events(), finite(), network_of(), recovery() (+5 more)

### Community 16 - "Frontend TS Config"
Cohesion: 0.15
Nodes (12): compilerOptions, jsx, lib, module, moduleResolution, noEmit, resolveJsonModule, skipLibCheck (+4 more)

### Community 17 - "datasets.py"
Cohesion: 0.15
Nodes (5): _attributes(), Dataset, _fixture(), _koramangala(), _load_engine_fixtures()

### Community 18 - "Backend Request Models"
Cohesion: 0.19
Nodes (7): CopilotRequest, Drainage, Rainfall, RepairHours, SimulateRequest, _Strict, Thresholds

### Community 19 - "test_scenario.py"
Cohesion: 0.09
Nodes (27): CascadeResult, air_quality_indicators(), evaluate_scenario(), Scenario, ScenarioResult, wind_effects(), WindEffects, make() (+19 more)

### Community 20 - "simulate.py"
Cohesion: 0.15
Nodes (6): _source_hash(), select_upgrades(), Selection, _digest(), _inputs(), _select()

### Community 21 - "Documentation Index"
Cohesion: 0.33
Nodes (6): FastAPI Backend, API Contract, Engineering Methodology, React Frontend, Geospatial Demo Data, Simulation Engine

### Community 22 - "RetrofitIQ"
Cohesion: 0.07
Nodes (27): Architecture, Before you start, Demo script, Offline fallback, Storyline, Three scripted scenarios, Datasets, Endpoints (+19 more)

### Community 23 - "test_scenarios_api.py"
Cohesion: 0.08
Nodes (27): load(), metric(), post(), request(), run(), test_active_hazards_follow_the_inputs(), test_air_quality_changes_indicators_only(), test_ambulance_route_before_and_after() (+19 more)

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

### Community 35 - "validate_heat_config"
Cohesion: 0.25
Nodes (6): assert_heat_config(), validate_heat_config(), test_invalid_heat_configurations_are_rejected(), test_the_configuration_validator_accepts_the_documented_defaults(), test_the_live_heat_configuration_satisfies_its_invariants(), test_the_validator_reads_the_live_constants_by_default()

### Community 36 - "Applying the RetrofitIQ bootstrap package"
Cohesion: 0.50
Nodes (3): Applying the RetrofitIQ bootstrap package, Important, Safe application workflow (PowerShell)

### Community 40 - "copilot.py"
Cohesion: 0.10
Nodes (13): _converse(), _figures(), _lost(), _matches(), _reply(), _schema(), _summary(), _tool() (+5 more)

### Community 41 - "types.ts"
Cohesion: 0.10
Nodes (27): Props, THRESHOLDS, applyPreset(), BOUNDS, FACILITY_TYPES, Form, text(), Accessibility (+19 more)

### Community 42 - "App.tsx"
Cohesion: 0.11
Nodes (19): App(), fromHash(), ModuleId, MODULES, CorridorMap(), positions(), Limitations(), Dashboard() (+11 more)

### Community 43 - "route_drainage"
Cohesion: 0.13
Nodes (14): network_from_graph(), route_drainage(), test_adapter_accepts_a_road_link_declared_in_either_direction(), test_adapter_defaults_capacity_and_storage_when_absent(), test_adapter_reads_the_layers_and_the_chain(), test_catchment_inflow_equals_total_runoff_on_a_single_chained_system(), test_mass_balance_holds_for_every_drain(), test_mass_balance_holds_for_the_whole_catchment() (+6 more)

### Community 44 - "with"
Cohesion: 0.10
Nodes (22): run, defaults, runs-on, steps, jobs, frontend, python, name (+14 more)

### Community 45 - "ProvenanceBadge"
Cohesion: 0.29
Nodes (16): Comparison(), ProvenanceBadge(), inr(), number(), Adaptation(), EFFECTS, Props, Strategies() (+8 more)

### Community 46 - "heat_model.py"
Cohesion: 0.15
Nodes (6): _clamp_factor(), _effective_temperature(), _finite_float(), _nominal_capacity(), aqi_band(), _finite()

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
Cohesion: 0.24
Nodes (17): askCopilot(), call(), copilotStatus(), getCatalogue(), looksComplete(), mockCatalogue(), post(), savedExample() (+9 more)

### Community 51 - "context.py"
Cohesion: 0.16
Nodes (7): build_context(), Context, _given(), _plan(), run_sensitivity(), record(), main()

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
Cohesion: 0.16
Nodes (9): AREA, CATALOGUE, COPILOT, fetchMock, go(), open(), ready(), SENSITIVITY (+1 more)

### Community 59 - "Hazard"
Cohesion: 0.28
Nodes (5): Hazard, test_explicit_intensity_overrides_depth_derived_intensity(), test_hazard_derives_intensity_from_depth_and_duration(), test_hazard_dict_exposes_resolved_values(), test_invalid_duration_is_rejected()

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

### Community 65 - "make_client"
Cohesion: 0.20
Nodes (6): CopilotUnavailable, make_client(), status(), areas(), copilot_status(), health()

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

### Community 83 - "buildRequest"
Cohesion: 0.33
Nodes (3): buildRequest(), validate(), check()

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

### Community 88 - "react-dom"
Cohesion: 0.50
Nodes (4): dependencies, react@^19.3.1, react-dom@^19.3.1, react-dom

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

## Knowledge Gaps
- **8 isolated node(s):** `React Frontend`, `Geospatial Demo Data`, `Engineering Methodology`, `Simulate API Contract`, `Agent Workflow` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 721 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `evaluate()` connect `Cascade Evaluation & Fixtures` to `Cascade Engine Internals`, `Heat Cascade Integration`, `Heat Model Evaluation`, `Heat Derating & Tests`, `json`, `adaptation_sim.py`, `Heat Sensitivity Rules`, `test_scenario.py`, `Hazard`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Heat` (e.g. with `evaluate()` and `evaluate_heat()`) actually correct?**
  _`Heat` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `React Frontend`, `Geospatial Demo Data`, `Engineering Methodology` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_hazard_model.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08970099667774087 - nodes in this community are weakly interconnected._
- **Why does `Heat` connect `Heat Model Evaluation` to `Cascade Evaluation & Fixtures`, `Cascade Engine Internals`, `Heat Cascade Integration`, `Heat Derating & Tests`, `Any`, `Heat Sensitivity Rules`, `heat_model.py`, `test_scenario.py`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `evaluate()` (e.g. with `Hazard` and `.as_dict()`) actually correct?**
  _`evaluate()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Evaluation & Fixtures` be split into smaller, more focused modules?**
  _Cohesion score 0.08448540706605223 - nodes in this community are weakly interconnected._