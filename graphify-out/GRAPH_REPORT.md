# Graph Report - RetrofitIQ  (2026-12-17)

## Corpus Check
- 155 files · ~114,924 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: (none) 9, .example 1, .ini 1)

## Summary
- 1975 nodes · 3990 edges · 143 communities (120 shown, 23 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 89 edges (avg confidence: 0.91)
- Token cost: 27,243 input · 6,360 output

## Graph Freshness
- Built from commit: `e9d55273`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- pytest
- test_copilot.py
- loader.py
- Cascade Engine Internals
- Contracts & Frontend Deps
- Heat Cascade Integration
- Heat Model Evaluation
- parametrize
- adaptation_sim.py
- evaluate_heat
- package.json
- properties
- json
- FastAPI Backend Routes
- Backend API Tests
- test_engine_integration.py
- Frontend TS Config
- City3D.tsx
- Backend Request Models
- App.test.tsx
- Adaptation.tsx
- AssetMap.tsx
- with
- simulate.ts
- Test Package Marker
- datasets.py
- Agent Workflow Doc
- Architecture Decisions
- Team Roles Doc
- simulate.py
- copilot.py
- record_demo.py
- hot_still_day.json
- context.py
- types.ts
- models.py
- route_drainage
- DrainResult
- App.tsx
- ambulance_route
- ambulance_route
- ambulance_route
- ambulance_route
- json
- Dashboard.tsx
- test_real_corridor.py
- compilerOptions
- Tools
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
- network_from_graph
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
- networkx
- RetrofitIQ README
- Data Provenance Register
- Simulation Engine Requirements
- cascade_events
- Developer tooling in this repository
- networkx
- guard.py
- test_scenarios_api.py
- test_guard.py
- Hazard
- equity
- equity
- equity
- equity
- RateLimit
- contract.test.ts
- scenario.spec.ts
- dependencies
- vitest
- scripts
- services
- heat_states_from_graph
- Deploying RetrofitIQ
- Things that need a person
- test_optimiser_method.py
- Pitch cheat-sheet
- Validation status
- vercel.json
- Chart

## God Nodes (most connected - your core abstractions)
1. `Heat` - 72 edges
2. `evaluate()` - 59 edges
3. `Hazard` - 53 edges
4. `base_graph()` - 49 edges
5. `evaluate_heat()` - 46 edges
6. `graph_with_heat_sensitive_power()` - 44 edges
7. `route_drainage()` - 39 edges
8. `Network` - 36 edges
9. `evaluate_heat()` - 33 edges
10. `run_simulation()` - 31 edges

## Surprising Connections (you probably didn't know these)
- `RetrofitIQ Pitch Preview` --references--> `Demo script`  [EXTRACTED]
  visuals-and-pitch/pitch/Team18_Abyss_preview.png → docs/DEMO.md
- `load_network()` --calls--> `network_from_graph()`  [INFERRED]
  geospatial/loader.py → simulation-engine/src/hazard_model.py
- `test_upgrade_catalogue_loads_and_matches_the_corridor()` --calls--> `load_upgrades()`  [EXTRACTED]
  simulation-engine/tests/geospatial/test_loader.py → geospatial/loader.py
- `_koramangala()` --calls--> `load_upgrades()`  [EXTRACTED]
  backend/app/datasets.py → geospatial/loader.py
- `_koramangala_real()` --calls--> `load_upgrades()`  [EXTRACTED]
  backend/app/datasets.py → geospatial/loader.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Core Documentation Stack** — agents, project_context, docs_architecture, docs_engineering_methodology, docs_decisions, docs_agent_workflow [INFERRED 1.00]
- **RetrofitIQ End-to-End Flow** — frontend_src_main, docs_end_to_end__ref__backend_app_main, docs_end_to_end__ref__simulation_engine [INFERRED 1.00]

## Communities (143 total, 23 thin omitted)

### Community 0 - "pytest"
Cohesion: 0.08
Nodes (43): _direct_service_loss(), evaluate(), facility_priority(), base_graph(), graph_with_a_blocked_road(), graph_with_empty_roads(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm() (+35 more)

### Community 1 - "test_copilot.py"
Cohesion: 0.23
Nodes (14): ask(), FakeClient, say(), test_a_failing_service_degrades_without_leaking_details(), test_a_refusal_is_reported(), test_an_invented_number_withholds_the_answer(), test_only_the_five_tools_are_offered(), test_replies_match_the_contract() (+6 more)

### Community 2 - "loader.py"
Cohesion: 0.15
Nodes (8): attach_measures(), load_network(), load_upgrades(), ProvenanceError, _read_payload(), validate(), _validate_effect(), validate_upgrades()

### Community 3 - "Cascade Engine Internals"
Cohesion: 0.08
Nodes (23): _baseline_risk(), cascade_scores(), _run(), CascadeResult, _center_of(), _default_entry(), _edge_segments(), _facility_drain() (+15 more)

### Community 4 - "Contracts & Frontend Deps"
Cohesion: 0.06
Nodes (29): validate_heat_config(), _effective_temperature(), heat_capacity_factor(), heat_state(), test_capacity_factor_is_monotonic_and_hits_the_configured_bounds(), test_capacity_factor_never_increases_with_temperature(), test_capacity_is_reduced_by_the_derating_factor(), test_crossing_the_stress_threshold_marks_the_asset_stressed() (+21 more)

### Community 5 - "Heat Cascade Integration"
Cohesion: 0.08
Nodes (29): assert_heat_config(), air_quality_indicators(), aqi_band(), evaluate_scenario(), _finite(), Scenario, ScenarioResult, wind_effects() (+21 more)

### Community 6 - "Heat Model Evaluation"
Cohesion: 0.10
Nodes (13): accessibility(), choke_points(), dependencies(), drainage(), events(), finite(), network_of(), recovery() (+5 more)

### Community 7 - "parametrize"
Cohesion: 0.12
Nodes (14): is_heat_sensitive(), test_a_falsey_marker_never_enables_the_heat_rule(), test_a_missing_marker_is_not_heat_sensitive(), test_a_non_numeric_rainfall_depth_is_rejected(), test_an_unreadable_marker_is_not_treated_as_an_opt_in(), test_documented_false_spellings_disable_the_marker(), test_documented_true_spellings_enable_the_marker(), test_evaluate_heat_rejects_a_bad_network() (+6 more)

### Community 8 - "adaptation_sim.py"
Cohesion: 0.08
Nodes (36): apply_upgrades(), benefit_per_rupee(), best_plan(), cheapest_first(), _check_budget(), compare_strategies(), _evaluate_plan(), _fits() (+28 more)

### Community 9 - "evaluate_heat"
Cohesion: 0.07
Nodes (28): evaluate_heat(), graph_with_heat_sensitive_power(), test_a_negative_rainfall_depth_is_rejected(), test_a_non_finite_rainfall_depth_is_rejected(), test_a_true_marker_is_still_recognised_end_to_end(), test_a_valid_exposure_still_overrides_the_ambient_temperature(), test_an_asset_can_override_its_own_exposure(), test_an_undamaged_run_reports_no_derating_in_either_field() (+20 more)

### Community 10 - "package.json"
Cohesion: 0.13
Nodes (21): devDependencies, jsdom@^31.3.0, @testing-library/react@^16.3.3, @types/leaflet@^1.9.23, @types/react@^19.3.4, @types/react-dom@^19.3.0, @types/three@^0.187.0, typescript@^7.0.2 (+13 more)

### Community 11 - "properties"
Cohesion: 0.05
Nodes (39): additionalProperties, description, type, description, type, additionalProperties, properties, required (+31 more)

### Community 12 - "json"
Cohesion: 0.10
Nodes (21): along(), build(), nearest_drain(), cost_entry(), drain_cost(), drain_file(), drain_points(), junction_index() (+13 more)

### Community 13 - "FastAPI Backend Routes"
Cohesion: 0.06
Nodes (32): Before you start, Demo script, Recorded Demo Scenarios, Offline fallback, Storyline, Three scripted scenarios, FastAPI App, Simulation Engine (+24 more)

### Community 14 - "Backend API Tests"
Cohesion: 0.11
Nodes (18): evaluate_heat(), Heat, test_a_drain_without_a_capacity_attribute_reports_no_capacity(), test_a_malformed_capacity_on_an_unmarked_asset_is_never_read(), test_a_negative_capacity_is_rejected(), test_a_non_finite_capacity_is_rejected(), test_a_non_numeric_capacity_is_rejected(), test_a_simply_absent_capacity_stays_legal() (+10 more)

### Community 15 - "test_engine_integration.py"
Cohesion: 0.14
Nodes (20): load(), metrics(), request(), run(), test_budget_changes_the_selection(), test_invalid_input_is_rejected(), test_nan_is_rejected(), test_rainfall_changes_the_result() (+12 more)

### Community 16 - "Frontend TS Config"
Cohesion: 0.12
Nodes (10): asset_temperature_c(), _clamp_factor(), _finite_float(), _flag_is_true(), HeatAssetResult, HeatResult, _is_graph_like(), _is_upgraded() (+2 more)

### Community 17 - "City3D.tsx"
Cohesion: 0.07
Nodes (41): between(), Building, BUILDINGS, centre(), chain(), City3D(), COLOUR, dispose() (+33 more)

### Community 18 - "Backend Request Models"
Cohesion: 0.10
Nodes (9): areas(), ask_copilot(), copilot_status(), _error(), health(), invalid_request(), sensitivity(), simulate() (+1 more)

### Community 19 - "App.test.tsx"
Cohesion: 0.13
Nodes (12): AREA, CATALOGUE, COPILOT, fetchMock, go(), open(), ready(), SENSITIVITY (+4 more)

### Community 20 - "Adaptation.tsx"
Cohesion: 0.19
Nodes (22): AssetDetail(), describe(), CategoryTag(), Comparison(), CostCheck(), ImpactHero(), go(), show() (+14 more)

### Community 21 - "AssetMap.tsx"
Cohesion: 0.11
Nodes (27): Props, AssetList(), AssetMap(), Legend(), Props, useOnline(), Box, CorridorMap() (+19 more)

### Community 22 - "with"
Cohesion: 0.10
Nodes (22): run, defaults, runs-on, steps, jobs, frontend, python, name (+14 more)

### Community 23 - "simulate.ts"
Cohesion: 0.15
Nodes (24): API_BASE, askCopilot(), call(), copilotStatus(), getCatalogue(), looksComplete(), mockCatalogue(), post() (+16 more)

### Community 24 - "Test Package Marker"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 25 - "datasets.py"
Cohesion: 0.09
Nodes (11): _attributes(), _cost_ranges(), CostRange, Dataset, _effect_note(), _fixture(), _koramangala(), _koramangala_real() (+3 more)

### Community 26 - "Agent Workflow Doc"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 27 - "Architecture Decisions"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 28 - "Team Roles Doc"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 29 - "simulate.py"
Cohesion: 0.09
Nodes (11): _source_hash(), select_upgrades(), Selection, _cost_scenarios(), _digest(), _effect_scenarios(), _equity(), _inputs() (+3 more)

### Community 30 - "copilot.py"
Cohesion: 0.14
Nodes (10): _converse(), CopilotUnavailable, _figures(), make_client(), _reply(), _schema(), _tool(), unverified_numbers() (+2 more)

### Community 31 - "record_demo.py"
Cohesion: 0.16
Nodes (7): write(), as_json(), page(), record(), request_for(), _section(), _table()

### Community 32 - "hot_still_day.json"
Cohesion: 0.11
Nodes (17): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, inputs, limitations (+9 more)

### Community 33 - "context.py"
Cohesion: 0.15
Nodes (8): build_context(), Context, _given(), people_served(), _weight_by_people(), _plan(), run_sensitivity(), record()

### Community 34 - "types.ts"
Cohesion: 0.09
Nodes (31): Props, THRESHOLDS, applyPreset(), BOUNDS, FACILITY_TYPES, Form, text(), Accessibility (+23 more)

### Community 35 - "models.py"
Cohesion: 0.16
Nodes (8): CopilotRequest, Drainage, Rainfall, RepairHours, SimulateRequest, _Strict, Thresholds, main()

### Community 36 - "route_drainage"
Cohesion: 0.08
Nodes (30): blocked_roads(), Drain, _effective_capacity(), failed_drains_from_graph(), failed_power_nodes(), HazardResult, _is_protected(), Network (+22 more)

### Community 38 - "App.tsx"
Cohesion: 0.09
Nodes (19): App(), adjust(), pickScenario(), picture(), renderModule(), City3D, fromHash(), ModuleId (+11 more)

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

### Community 43 - "json"
Cohesion: 0.24
Nodes (6): build(), distance_to_line(), in_scene(), main(), mark_neighbours(), xz()

### Community 44 - "Dashboard.tsx"
Cohesion: 0.11
Nodes (27): Props, bannerText(), NO_3D, Safe3D, Props, City3D, Dashboard(), LEGEND (+19 more)

### Community 45 - "test_real_corridor.py"
Cohesion: 0.22
Nodes (12): body(), corridor(), test_a_chosen_nature_measure_reduces_runoff_and_can_join_a_drain_upgrade(), test_drain_costs_are_the_published_rate_times_the_mapped_reach(), test_equity_weighting_scales_by_assumed_people_and_keeps_the_unit(), test_every_source_is_recorded_in_the_manifest(), test_every_upgrade_is_ranked_under_both_weightings(), test_grey_nature_and_mixed_portfolios_are_compared() (+4 more)

### Community 46 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, jsx, lib, module, moduleResolution, noEmit, resolveJsonModule, skipLibCheck (+4 more)

### Community 47 - "Tools"
Cohesion: 0.13
Nodes (8): _lost(), _matches(), _summary(), Tools, _validated(), test_arguments_cannot_bypass_validation(), test_bad_requests_are_rejected(), test_what_if_and_budget_tools_run_the_model()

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
Cohesion: 0.25
Nodes (7): Checklist, Decisions and assumptions, Hackathon finishing tasks (branch `feat/hackathon-finish`, not merged), Latest test results, Next step, Provenance mapping, RetrofitIQ finishing work — progress

### Community 70 - "intervention"
Cohesion: 0.18
Nodes (11): intervention, budget_inr, cost_scenarios, effect_scenarios, optimiser_method, options, portfolios, ranking (+3 more)

### Community 71 - "intervention"
Cohesion: 0.18
Nodes (11): intervention, budget_inr, cost_scenarios, effect_scenarios, optimiser_method, options, portfolios, ranking (+3 more)

### Community 72 - "intervention"
Cohesion: 0.18
Nodes (11): intervention, budget_inr, cost_scenarios, effect_scenarios, optimiser_method, options, portfolios, ranking (+3 more)

### Community 73 - "intervention"
Cohesion: 0.18
Nodes (11): intervention, budget_inr, cost_scenarios, effect_scenarios, optimiser_method, options, portfolios, ranking (+3 more)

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

### Community 93 - "network_from_graph"
Cohesion: 0.11
Nodes (13): network_from_graph(), test_adapter_accepts_a_road_link_declared_in_either_direction(), test_adapter_defaults_capacity_and_storage_when_absent(), test_adapter_reads_the_layers_and_the_chain(), test_catchment_inflow_equals_total_runoff_on_a_single_chained_system(), test_mass_balance_holds_for_every_drain(), test_mass_balance_holds_for_the_whole_catchment(), test_mass_balance_with_a_collapsed_drain() (+5 more)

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

### Community 112 - "networkx"
Cohesion: 0.16
Nodes (14): build_graph(), load_corridor(), storm(), test_bad_or_missing_provenance_is_rejected(), test_bad_upgrade_catalogue_is_rejected(), test_end_to_end_run_is_deterministic_and_leaves_the_graph_alone(), test_every_value_has_a_provenance_class(), test_exact_size_and_layers() (+6 more)

### Community 117 - "cascade_events"
Cohesion: 0.67
Nodes (3): cascade_events, after, baseline

### Community 119 - "networkx"
Cohesion: 0.26
Nodes (9): corridor(), route(), storm(), test_a_measure_that_is_switched_off_changes_nothing(), test_a_run_leaves_the_graph_alone(), test_each_measure_cuts_overflow_and_the_water_still_balances(), test_each_measure_reaches_the_cascade(), test_stronger_assumptions_never_give_more_overflow() (+1 more)

### Community 120 - "guard.py"
Cohesion: 0.15
Nodes (5): status(), allowed_origins(), demo_token(), token_accepted(), test_origins_default_to_local_dev_and_can_be_configured()

### Community 121 - "test_scenarios_api.py"
Cohesion: 0.19
Nodes (20): load(), metric(), post(), request(), run(), test_active_hazards_follow_the_inputs(), test_air_quality_changes_indicators_only(), test_ambulance_route_before_and_after() (+12 more)

### Community 123 - "Hazard"
Cohesion: 0.25
Nodes (6): _step_t0(), Hazard, test_explicit_intensity_overrides_depth_derived_intensity(), test_hazard_derives_intensity_from_depth_and_duration(), test_hazard_dict_exposes_resolved_values(), test_invalid_duration_is_rejected()

### Community 124 - "equity"
Cohesion: 0.33
Nodes (6): equity, available, enabled, facilities, plan_changed, plan_other_weighting

### Community 125 - "equity"
Cohesion: 0.33
Nodes (6): equity, available, enabled, facilities, plan_changed, plan_other_weighting

### Community 126 - "equity"
Cohesion: 0.33
Nodes (6): equity, available, enabled, facilities, plan_changed, plan_other_weighting

### Community 127 - "equity"
Cohesion: 0.33
Nodes (6): equity, available, enabled, facilities, plan_changed, plan_other_weighting

### Community 129 - "contract.test.ts"
Cohesion: 0.29
Nodes (3): ajv@^8.20.0, ajv, ajv

### Community 130 - "scenario.spec.ts"
Cohesion: 0.29
Nodes (3): BLANK_TILE, @playwright/test@^1.66.0, @playwright/test

### Community 131 - "dependencies"
Cohesion: 0.29
Nodes (7): dependencies, leaflet@^1.9.4, react@^19.3.1, react-dom@^19.3.1, three@^0.187.0, react-dom, three

### Community 132 - "vitest"
Cohesion: 0.40
Nodes (4): @vitejs/plugin-react@^6.3.1, vitest@^5.1.2, @vitejs/plugin-react, vitest

### Community 133 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, e2e, test

### Community 134 - "services"
Cohesion: 0.17
Nodes (11): key, sync, value, services, buildCommand, envVars, healthCheckPath, name (+3 more)

### Community 135 - "heat_states_from_graph"
Cohesion: 0.25
Nodes (7): heat_states_from_graph(), graph_with_heat_sensitive_facilities(), test_heat_states_from_graph_classifies_only_opted_in_nodes(), test_heat_states_from_graph_handles_none_and_empty_graphs(), test_heat_states_from_graph_honours_an_asset_exposure_override(), test_heat_states_from_graph_is_deterministically_ordered(), test_only_marked_assets_are_classified_by_heat()

### Community 136 - "Deploying RetrofitIQ"
Cohesion: 0.25
Nodes (7): 1. Backend (Render), 2. Frontend (Vercel), 3. Connect them, Before sharing a public link, Check a production build locally, Deploying RetrofitIQ, Environment variables

### Community 137 - "Things that need a person"
Cohesion: 0.29
Nodes (6): Before presenting, Decisions, Local knowledge and field checks, Needs credentials, Sources not found or not verified, Things that need a person

### Community 138 - "test_optimiser_method.py"
Cohesion: 0.47
Nodes (3): post(), test_large_catalogues_switch_to_greedy_and_say_so(), test_small_catalogues_are_searched_exhaustively()

### Community 139 - "Pitch cheat-sheet"
Cohesion: 0.33
Nodes (5): Headline result, Likely hard questions, Other results to have ready, Pitch cheat-sheet, The six judging criteria

### Community 140 - "Validation status"
Cohesion: 0.40
Nodes (4): Comparison with the model, Not obtained, Public reports found, Validation status

### Community 141 - "vercel.json"
Cohesion: 0.40
Nodes (4): buildCommand, installCommand, outputDirectory, $schema

### Community 142 - "Chart"
Cohesion: 0.83
Nodes (4): Chart(), path(), x(), y()

## Knowledge Gaps
- **19 isolated node(s):** `Backend Requirements`, `Graphify Skill`, `API Contract — RetrofitIQ`, `Agent Workflow`, `Bengaluru Data Sources` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 919 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Hazard` connect `Hazard` to `pytest`, `Cascade Engine Internals`, `route_drainage`, `Heat Cascade Integration`, `Contracts & Frontend Deps`, `parametrize`, `adaptation_sim.py`, `evaluate_heat`, `networkx`, `networkx`, `network_from_graph`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Heat` (e.g. with `evaluate()` and `evaluate_heat()`) actually correct?**
  _`Heat` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Backend Requirements`, `Graphify Skill`, `API Contract — RetrofitIQ` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.0773892773892774 - nodes in this community are weakly interconnected._
- **Why does `evaluate()` connect `pytest` to `Cascade Engine Internals`, `Contracts & Frontend Deps`, `Heat Cascade Integration`, `parametrize`, `adaptation_sim.py`, `evaluate_heat`, `Backend API Tests`, `networkx`, `networkx`, `Hazard`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `evaluate()` (e.g. with `Hazard` and `.as_dict()`) actually correct?**
  _`evaluate()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Engine Internals` be split into smaller, more focused modules?**
  _Cohesion score 0.08048103607770583 - nodes in this community are weakly interconnected._