# Graph Report - RetrofitIQ  (2026-12-17)

## Corpus Check
- 203 files · ~152,395 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .pmtiles 1)

## Summary
- 2756 nodes · 5504 edges · 191 communities (170 shown, 21 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 128 edges (avg confidence: 0.91)
- Token cost: 27,243 input · 6,360 output

## Graph Freshness
- Built from commit: `8faf5334`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- pytest
- test_copilot.py
- load_corridor
- Cascade Engine Internals
- Contracts & Frontend Deps
- Heat Cascade Integration
- run_simulation
- networkx
- adaptation_sim.py
- evaluate_heat
- package.json
- properties
- json
- RetrofitIQ
- Backend API Tests
- test_engine_integration.py
- Frontend TS Config
- City3D.tsx
- Backend Request Models
- App.test.tsx
- SimulateResponse
- AssetMap.tsx
- with
- Chart
- Test Package Marker
- datasets.py
- Agent Workflow Doc
- Architecture Decisions
- Team Roles Doc
- properties
- copilot.py
- record_demo.py
- hot_still_day.json
- SimulateRequest
- optimise_upgrades
- models.py
- network_from_graph
- hazard_model.py
- App.tsx
- ambulance_route
- ambulance_route
- ambulance_route
- ambulance_route
- json
- simulate.py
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
- README.md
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
- shapes.py
- affected_assets
- after
- baseline
- cascade_events
- Simulation Engine
- Backend — RetrofitIQ
- .claude/CLAUDE.md
- dev.sh
- scripts/README.md
- test_topology_scores.py
- Backend Requirements
- Graphify Skill
- API Contract — RetrofitIQ
- simulate.ts
- Bengaluru Data Sources
- Architecture Decisions
- types.ts
- Frontend Entry Point
- test_optimiser_scaling.py
- RetrofitIQ README
- city.py
- Simulation Engine Requirements
- valley/manifest.json
- city-simulate-request.schema.json
- networkx
- test_adaptation.py
- test_scenarios_api.py
- test_guard.py
- properties
- equity
- equity
- equity
- equity
- RateLimit
- validate_heat_config
- properties
- math
- Part 2: current optimiser behaviour
- properties
- services
- heat_states_from_graph
- Deploying RetrofitIQ
- Things that need a person
- loader.py
- Pitch cheat-sheet
- Validation status
- vercel.json
- test_city_store.py
- properties
- provenance_summary
- test_city_api.py
- HazardResult
- affected
- type
- area-spread-request.schema.json
- build_tiles.py
- feature_counts
- attach_measures
- area.py
- AreaMap.tsx
- Running RetrofitIQ end to end
- @playwright/test
- dependencies
- Demo script
- counts
- counts
- counts
- areas.py
- provenance_summary
- City.test.tsx
- end-to-end.md
- Demo script: RetrofitIQ
- scripts
- network_fixture.py
- scope
- Hazard
- test_valley.py
- city-simulate-response.schema.json
- How the three strategies differ
- Data contract
- Sensitivity testing notes
- Optimisation workflow
- properties
- context.py
- properties
- guard.py
- spread
- properties
- items
- Dashboard.tsx
- City.test.tsx
- _ranking
- time_valley.py
- drains
- facilities
- people_served

## God Nodes (most connected - your core abstractions)
1. `Heat` - 72 edges
2. `evaluate()` - 64 edges
3. `Hazard` - 60 edges
4. `base_graph()` - 54 edges
5. `evaluate_heat()` - 46 edges
6. `graph_with_heat_sensitive_power()` - 44 edges
7. `route_drainage()` - 43 edges
8. `Network` - 40 edges
9. `optimise_upgrades()` - 38 edges
10. `graph_with_empty_roads()` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Format checks` --references--> `Network`  [INFERRED]
  visuals-and-pitch/integration-checklist.md → simulation-engine/src/hazard_model.py
- `3. The cascade (60 seconds)` --references--> `graph_with_empty_roads()`  [INFERRED]
  visuals-and-pitch/pitch/demo_script.md → simulation-engine/tests/network_fixture.py
- `Fixture comparison (illustrative only)` --references--> `graph_with_empty_roads()`  [INFERRED]
  visuals-and-pitch/pitch/optimisation-objective.md → simulation-engine/tests/network_fixture.py
- `Run checks once data arrives` --references--> `optimise_upgrades()`  [INFERRED]
  visuals-and-pitch/integration-checklist.md → simulation-engine/src/adaptation_sim.py
- `4. Choosing upgrades (90 seconds)` --references--> `compare_strategies()`  [INFERRED]
  visuals-and-pitch/pitch/demo_script.md → simulation-engine/src/adaptation_sim.py

## Import Cycles
- 2-file cycle: `backend/app/areas.py -> backend/app/datasets.py -> backend/app/areas.py`

## Hyperedges (group relationships)
- **Core Documentation Stack** — agents, project_context, docs_architecture, docs_engineering_methodology, docs_decisions, docs_agent_workflow [INFERRED 1.00]
- **RetrofitIQ End-to-End Flow** — frontend_src_main, docs_end_to_end__ref__backend_app_main, docs_end_to_end__ref__simulation_engine [INFERRED 1.00]

## Communities (191 total, 21 thin omitted)

### Community 0 - "pytest"
Cohesion: 0.09
Nodes (38): evaluate(), base_graph(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm(), test_blocking_the_hospital_spur_reaches_the_hospital_too(), test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic(), test_cascade_reachability_is_computed_from_the_entry_node(), test_cascade_score_is_service_loss_when_that_asset_alone_fails() (+30 more)

### Community 1 - "test_copilot.py"
Cohesion: 0.23
Nodes (14): ask(), FakeClient, say(), test_a_failing_service_degrades_without_leaking_details(), test_a_refusal_is_reported(), test_an_invented_number_withholds_the_answer(), test_only_the_five_tools_are_offered(), test_replies_match_the_contract() (+6 more)

### Community 2 - "load_corridor"
Cohesion: 0.16
Nodes (15): load_corridor(), load_network(), storm(), test_bad_or_missing_provenance_is_rejected(), test_bad_upgrade_catalogue_is_rejected(), test_end_to_end_run_is_deterministic_and_leaves_the_graph_alone(), test_every_value_has_a_provenance_class(), test_exact_size_and_layers() (+7 more)

### Community 3 - "Cascade Engine Internals"
Cohesion: 0.07
Nodes (30): _baseline_risk(), cascade_scores(), cascade_scores_by_rerun(), _run(), CascadeResult, _center_of(), _default_entry(), _direct_service_loss() (+22 more)

### Community 4 - "Contracts & Frontend Deps"
Cohesion: 0.08
Nodes (22): _effective_temperature(), heat_capacity_factor(), heat_state(), test_capacity_factor_is_monotonic_and_hits_the_configured_bounds(), test_capacity_factor_never_increases_with_temperature(), test_capacity_is_reduced_by_the_derating_factor(), test_crossing_the_stress_threshold_marks_the_asset_stressed(), test_extreme_temperatures_do_not_exceed_the_capacity_bounds() (+14 more)

### Community 5 - "Heat Cascade Integration"
Cohesion: 0.09
Nodes (28): air_quality_indicators(), aqi_band(), evaluate_scenario(), _finite(), Scenario, ScenarioResult, wind_effects(), WindEffects (+20 more)

### Community 6 - "run_simulation"
Cohesion: 0.09
Nodes (14): accessibility(), choke_points(), dependencies(), drainage(), events(), finite(), network_of(), recovery() (+6 more)

### Community 7 - "networkx"
Cohesion: 0.10
Nodes (14): build_graph(), assemble(), build(), drain_graph(), main(), manifest(), Nearby, reaches() (+6 more)

### Community 8 - "adaptation_sim.py"
Cohesion: 0.18
Nodes (13): best_plan(), cheapest_first(), _check_budget(), compare_strategies(), _evaluate_plan(), _fits(), _greedy(), greedy_benefit_per_cost() (+5 more)

### Community 9 - "evaluate_heat"
Cohesion: 0.07
Nodes (32): evaluate_heat(), graph_with_heat_sensitive_power(), test_a_negative_rainfall_depth_is_rejected(), test_a_non_finite_rainfall_depth_is_rejected(), test_a_non_numeric_rainfall_depth_is_rejected(), test_a_true_marker_is_still_recognised_end_to_end(), test_a_valid_exposure_still_overrides_the_ambient_temperature(), test_an_asset_can_override_its_own_exposure() (+24 more)

### Community 10 - "package.json"
Cohesion: 0.13
Nodes (21): devDependencies, ajv@^8.20.0, jsdom@^31.3.0, @types/leaflet@^1.9.23, @types/react@^19.3.4, @types/react-dom@^19.3.0, @types/three@^0.187.0, typescript@^7.0.2 (+13 more)

### Community 11 - "properties"
Cohesion: 0.05
Nodes (39): additionalProperties, description, type, description, type, additionalProperties, properties, required (+31 more)

### Community 12 - "json"
Cohesion: 0.10
Nodes (21): along(), build(), nearest_drain(), cost_entry(), drain_cost(), drain_file(), drain_points(), junction_index() (+13 more)

### Community 13 - "RetrofitIQ"
Cohesion: 0.20
Nodes (10): Current status, Data honesty and provenance, Engineering boundaries, Quickstart, Repository layout, RetrofitIQ, Scope priorities, Shared development across three laptops (+2 more)

### Community 14 - "Backend API Tests"
Cohesion: 0.09
Nodes (20): evaluate_heat(), Heat, test_a_drain_without_a_capacity_attribute_reports_no_capacity(), test_a_malformed_capacity_on_an_unmarked_asset_is_never_read(), test_a_negative_capacity_is_rejected(), test_a_non_finite_capacity_is_rejected(), test_a_non_numeric_capacity_is_rejected(), test_a_simply_absent_capacity_stays_legal() (+12 more)

### Community 15 - "test_engine_integration.py"
Cohesion: 0.14
Nodes (20): load(), metrics(), request(), run(), test_budget_changes_the_selection(), test_invalid_input_is_rejected(), test_nan_is_rejected(), test_rainfall_changes_the_result() (+12 more)

### Community 16 - "Frontend TS Config"
Cohesion: 0.07
Nodes (20): asset_temperature_c(), _clamp_factor(), _finite_float(), _flag_is_true(), HeatAssetResult, HeatResult, _is_graph_like(), is_heat_sensitive() (+12 more)

### Community 17 - "City3D.tsx"
Cohesion: 0.06
Nodes (49): at(), Building, centre(), chain(), changes(), circle(), City3D(), clamp() (+41 more)

### Community 18 - "Backend Request Models"
Cohesion: 0.09
Nodes (16): status(), _area_entry(), area_scene(), area_spread(), areas(), ask_copilot(), built_area(), city_provenance() (+8 more)

### Community 19 - "App.test.tsx"
Cohesion: 0.10
Nodes (23): AREA, CATALOGUE, COPILOT, fetchMock, go(), open(), ready(), SENSITIVITY (+15 more)

### Community 20 - "SimulateResponse"
Cohesion: 0.22
Nodes (21): AdaptationOverview(), lossOf(), Point, Props, RAIN_MM, useSweep(), CategoryTag(), Props (+13 more)

### Community 21 - "AssetMap.tsx"
Cohesion: 0.09
Nodes (35): leaflet@^1.9.4, AssetDetail(), describe(), Props, AssetList(), AssetMap(), Legend(), Props (+27 more)

### Community 22 - "with"
Cohesion: 0.10
Nodes (22): run, defaults, runs-on, steps, jobs, frontend, python, name (+14 more)

### Community 23 - "Chart"
Cohesion: 0.83
Nodes (4): Chart(), path(), x(), y()

### Community 24 - "Test Package Marker"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 25 - "datasets.py"
Cohesion: 0.09
Nodes (11): _attributes(), _cost_ranges(), CostRange, Dataset, _Datasets, _effect_note(), _fixture(), _koramangala() (+3 more)

### Community 26 - "Agent Workflow Doc"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 27 - "Architecture Decisions"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 28 - "Team Roles Doc"
Cohesion: 0.10
Nodes (19): active_hazards, assumptions, choke_points, comparison, dataset_version, dependencies, indicators, air_quality (+11 more)

### Community 29 - "properties"
Cohesion: 0.04
Nodes (44): additionalProperties, type, items, type, type, minimum, type, minimum (+36 more)

### Community 30 - "copilot.py"
Cohesion: 0.14
Nodes (10): _converse(), CopilotUnavailable, _figures(), make_client(), _reply(), _schema(), _tool(), unverified_numbers() (+2 more)

### Community 31 - "record_demo.py"
Cohesion: 0.16
Nodes (6): as_json(), page(), record(), request_for(), _section(), _table()

### Community 32 - "hot_still_day.json"
Cohesion: 0.10
Nodes (20): active_hazards, assumptions, cascade_events, after, baseline, choke_points, comparison, dataset_version (+12 more)

### Community 33 - "SimulateRequest"
Cohesion: 0.17
Nodes (5): SimulateRequest, _plan(), run_sensitivity(), record(), main()

### Community 34 - "optimise_upgrades"
Cohesion: 0.17
Nodes (23): apply_upgrades(), optimise_upgrades(), Upgrade, graph_with_empty_roads(), test_apply_upgrades_tags_targets_on_a_copy(), test_budget_sweep_respects_budget_and_picks_best_affordable(), test_cheapest_first_greedy_order_and_skipped_oversized_item(), test_compare_strategies_returns_optimum_and_both_greedy_plans() (+15 more)

### Community 35 - "models.py"
Cohesion: 0.24
Nodes (8): CitySimulateRequest, CopilotRequest, Drainage, Rainfall, RepairHours, SpreadRequest, _Strict, Thresholds

### Community 36 - "network_from_graph"
Cohesion: 0.11
Nodes (17): network_from_graph(), route_drainage(), test_upstream_closure_routes_the_same_as_the_whole_catchment(), test_every_drain_is_routed_and_the_water_balances(), test_adapter_accepts_a_road_link_declared_in_either_direction(), test_adapter_defaults_capacity_and_storage_when_absent(), test_adapter_reads_the_layers_and_the_chain(), test_catchment_inflow_equals_total_runoff_on_a_single_chained_system() (+9 more)

### Community 37 - "hazard_model.py"
Cohesion: 0.07
Nodes (30): power_states_with_offline_voltage(), Drain, _effective_capacity(), failed_drains_from_graph(), failed_power_nodes(), _is_protected(), Network, _order_by_downstream() (+22 more)

### Community 38 - "App.tsx"
Cohesion: 0.09
Nodes (24): App(), adjust(), openArea(), openModule(), pickScenario(), picture(), renderModule(), City (+16 more)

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
Cohesion: 0.14
Nodes (11): test_every_source_is_recorded_in_the_manifest(), write(), build(), distance_to_line(), in_scene(), main(), mark_neighbours(), xz() (+3 more)

### Community 44 - "simulate.py"
Cohesion: 0.12
Nodes (9): _source_hash(), select_upgrades(), Selection, _cost_scenarios(), _digest(), _effect_scenarios(), _equity(), _portfolios() (+1 more)

### Community 45 - "test_real_corridor.py"
Cohesion: 0.24
Nodes (11): body(), corridor(), test_a_chosen_nature_measure_reduces_runoff_and_can_join_a_drain_upgrade(), test_drain_costs_are_the_published_rate_times_the_mapped_reach(), test_equity_weighting_scales_by_assumed_people_and_keeps_the_unit(), test_every_upgrade_is_ranked_under_both_weightings(), test_grey_nature_and_mixed_portfolios_are_compared(), test_only_positions_names_and_road_connectivity_are_marked_real() (+3 more)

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
Cohesion: 0.25
Nodes (8): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, after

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
Cohesion: 0.22
Nodes (9): discharged_m3, drains, mass_balance_residual_m3, overflow_m3, peak_flow_m3s, runoff_volume_m3, stored_m3, drainage (+1 more)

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

### Community 80 - "README.md"
Cohesion: 0.20
Nodes (8): Agent Workflow, Architecture, Team Roles and File Ownership, Developer tooling in this repository, Secrets, Project Context, Data Provenance Register, RetrofitIQ — Shared Development Status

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

### Community 93 - "shapes.py"
Cohesion: 0.25
Nodes (4): cell_of(), pack(), unpack(), within()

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

### Community 103 - "test_topology_scores.py"
Cohesion: 0.12
Nodes (8): build(), assert_same(), random_network(), test_blocking_the_entry_cuts_off_everything_else(), test_no_entry_means_no_topology(), test_same_scores_on_every_dataset(), test_same_scores_on_random_networks(), upgrade_names()

### Community 107 - "simulate.ts"
Cohesion: 0.19
Nodes (23): API_BASE, askCopilot(), call(), copilotStatus(), getArea(), getCatalogue(), getCityCatchments(), getScene() (+15 more)

### Community 110 - "types.ts"
Cohesion: 0.07
Nodes (39): Props, Simulator(), field(), simple(), THRESHOLDS, applyPreset(), BOUNDS, validate() (+31 more)

### Community 112 - "test_optimiser_scaling.py"
Cohesion: 0.21
Nodes (9): corridor_case(), evaluator(), made_up(), test_a_large_catalogue_needs_far_fewer_evaluations_than_every_plan(), test_greedy_can_be_worse_than_exact_and_says_so_through_its_method(), test_greedy_finds_two_upgrades_that_only_work_together(), test_greedy_matches_the_exact_optimum_when_benefits_simply_add(), test_greedy_stays_within_budget_and_never_beats_the_exact_optimum() (+1 more)

### Community 114 - "city.py"
Cohesion: 0.09
Nodes (16): compute(), dataset_version(), _label(), _labels(), ledger(), load_run(), _nearest_road(), _prepared() (+8 more)

### Community 117 - "valley/manifest.json"
Cohesion: 0.20
Nodes (9): area_id, assumed_attributes_synthetic_flag, bbox_south_west_north_east, feature_counts, critical_service, drainage, power, road (+1 more)

### Community 118 - "city-simulate-request.schema.json"
Cohesion: 0.08
Nodes (24): additionalProperties, pattern, type, exclusiveMinimum, maximum, type, properties, catchment_id (+16 more)

### Community 119 - "networkx"
Cohesion: 0.26
Nodes (9): corridor(), route(), storm(), test_a_measure_that_is_switched_off_changes_nothing(), test_a_run_leaves_the_graph_alone(), test_each_measure_cuts_overflow_and_the_water_still_balances(), test_each_measure_reaches_the_cascade(), test_stronger_assumptions_never_give_more_overflow() (+1 more)

### Community 120 - "test_adaptation.py"
Cohesion: 0.23
Nodes (11): benefit_per_rupee(), storm(), test_a_hardened_pump_keeps_running_without_its_substation(), test_benefit_per_rupee_is_loss_avoided_over_cost(), test_greedy_orders_follow_their_rules(), test_impossible_budgets_are_rejected(), test_impossible_costs_are_rejected(), test_no_strategy_exceeds_the_budget_and_the_optimum_is_never_beaten() (+3 more)

### Community 121 - "test_scenarios_api.py"
Cohesion: 0.08
Nodes (37): response_validator(), run(), schema(), test_an_area_is_described_like_a_registered_dataset_but_not_listed(), test_it_simulates_and_its_upgrades_have_an_effect(), test_no_two_assets_are_drawn_on_top_of_each_other(), test_places_with_no_area_are_refused(), test_the_report_finds_a_route_and_lists_only_roads_as_blocked_by_drains() (+29 more)

### Community 122 - "test_guard.py"
Cohesion: 0.14
Nodes (4): allowed_origins(), clean(), test_a_bad_setting_falls_back_to_the_default(), test_origins_default_to_local_dev_and_can_be_configured()

### Community 123 - "properties"
Cohesion: 0.11
Nodes (18): items, type, type, type, properties, assumptions, dataset_version, model_version (+10 more)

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

### Community 129 - "validate_heat_config"
Cohesion: 0.25
Nodes (6): assert_heat_config(), validate_heat_config(), test_invalid_heat_configurations_are_rejected(), test_the_configuration_validator_accepts_the_documented_defaults(), test_the_live_heat_configuration_satisfies_its_invariants(), test_the_validator_reads_the_live_constants_by_default()

### Community 130 - "properties"
Cohesion: 0.10
Nodes (21): minimum, type, minimum, type, type, minimum, type, minimum (+13 more)

### Community 131 - "math"
Cohesion: 0.10
Nodes (14): catalogue(), city_catchments(), build(), catchment_groups(), main(), outlet_of(), route(), within() (+6 more)

### Community 132 - "Part 2: current optimiser behaviour"
Cohesion: 0.25
Nodes (7): Contract gap to resolve with the API owner, Format checks, Integration notes and compatibility checklist, Part 2: current optimiser behaviour, Part 3: geospatial integration checklist, Run checks once data arrives, Upgrade and cost checks

### Community 133 - "properties"
Cohesion: 0.10
Nodes (20): additionalProperties, type, properties, required, type, type, type, type (+12 more)

### Community 134 - "services"
Cohesion: 0.17
Nodes (11): key, sync, value, services, buildCommand, envVars, healthCheckPath, name (+3 more)

### Community 135 - "heat_states_from_graph"
Cohesion: 0.25
Nodes (7): heat_states_from_graph(), graph_with_heat_sensitive_facilities(), test_heat_states_from_graph_classifies_only_opted_in_nodes(), test_heat_states_from_graph_handles_none_and_empty_graphs(), test_heat_states_from_graph_honours_an_asset_exposure_override(), test_heat_states_from_graph_is_deterministically_ordered(), test_only_marked_assets_are_classified_by_heat()

### Community 136 - "Deploying RetrofitIQ"
Cohesion: 0.22
Nodes (8): 1. Backend (Render), 2. Frontend (Vercel), 3. Connect them, Before sharing a public link, Check a production build locally, City map, Deploying RetrofitIQ, Environment variables

### Community 137 - "Things that need a person"
Cohesion: 0.29
Nodes (6): Before presenting, Decisions, Local knowledge and field checks, Needs credentials, Sources not found or not verified, Things that need a person

### Community 138 - "loader.py"
Cohesion: 0.19
Nodes (6): load_upgrades(), ProvenanceError, _read_payload(), validate(), _validate_effect(), validate_upgrades()

### Community 139 - "Pitch cheat-sheet"
Cohesion: 0.33
Nodes (5): Headline result, Likely hard questions, Other results to have ready, Pitch cheat-sheet, The six judging criteria

### Community 140 - "Validation status"
Cohesion: 0.40
Nodes (4): Comparison with the model, Not obtained, Public reports found, Validation status

### Community 141 - "vercel.json"
Cohesion: 0.40
Nodes (4): buildCommand, installCommand, outputDirectory, $schema

### Community 142 - "test_city_store.py"
Cohesion: 0.10
Nodes (20): catchments_in(), _edge(), extract(), linked(), list_catchments(), _node(), UnknownCatchment, upstream_closure() (+12 more)

### Community 143 - "properties"
Cohesion: 0.11
Nodes (19): type, properties, type, type, type, type, type, asset_id (+11 more)

### Community 144 - "provenance_summary"
Cohesion: 0.12
Nodes (17): minimum, type, additionalProperties, type, counts, provenance_summary, total_values, user_assumption_share (+9 more)

### Community 145 - "test_city_api.py"
Cohesion: 0.19
Nodes (9): run_store(), schema(), simulate(), test_a_run_matches_the_contract_and_stays_in_scope(), test_bad_requests_are_refused(), test_catalogue_matches_the_contract(), test_dry_weather_loses_nothing(), test_same_request_gives_the_same_run_and_it_is_kept() (+1 more)

### Community 146 - "HazardResult"
Cohesion: 0.13
Nodes (6): blocked_roads(), DrainResult, HazardResult, _measures_of(), road_overflow_volume(), test_road_blocking_uses_the_config_overflow_threshold()

### Community 147 - "affected"
Cohesion: 0.12
Nodes (18): additionalProperties, properties, required, type, minimum, type, minimum, type (+10 more)

### Community 148 - "type"
Cohesion: 0.26
Nodes (12): items, type, items, items, additionalProperties, required, type, items (+4 more)

### Community 149 - "area-spread-request.schema.json"
Cohesion: 0.08
Nodes (23): additionalProperties, exclusiveMinimum, maximum, type, items, maxItems, type, type (+15 more)

### Community 150 - "build_tiles.py"
Cohesion: 0.26
Nodes (6): build(), encode(), features(), main(), tiles_of(), world()

### Community 151 - "feature_counts"
Cohesion: 0.15
Nodes (12): area_id, assumed_attributes_synthetic_flag, dataset_version, feature_counts, catchments, drains, facilities, roads (+4 more)

### Community 153 - "area.py"
Cohesion: 0.12
Nodes (4): build(), _reaches(), scene(), UnknownArea

### Community 154 - "AreaMap.tsx"
Cohesion: 0.18
Nodes (17): AreaMap(), collection(), feature(), LonLat, only(), Props, Shape, Tag (+9 more)

### Community 155 - "Running RetrofitIQ end to end"
Cohesion: 0.22
Nodes (9): Datasets, Endpoints, Environment variables, Example, Known limitations, Running RetrofitIQ end to end, Start the backend, Start the frontend (+1 more)

### Community 156 - "@playwright/test"
Cohesion: 0.17
Nodes (6): BLANK, FIRST_RUN, BLANK_TILE, BLANK_TILE, @playwright/test@^1.66.0, @playwright/test

### Community 157 - "dependencies"
Cohesion: 0.25
Nodes (8): dependencies, maplibre-gl@^6.22.0, pmtiles@^4.5.0, react@^19.3.1, react-dom@^19.3.1, three@^0.187.0, pmtiles, three

### Community 158 - "Demo script"
Cohesion: 0.25
Nodes (7): Before you start, Demo script, Offline fallback, Storyline, Three scripted scenarios, RetrofitIQ Pitch Preview, RetrofitIQ Pitch Deck

### Community 159 - "counts"
Cohesion: 0.25
Nodes (8): ESTIMATED_ATTRIBUTE, REAL_SOURCE_GEOMETRY, SYNTHETIC_ASSET, USER_ASSUMPTION, provenance_summary, counts, total_values, user_assumption_share

### Community 160 - "counts"
Cohesion: 0.25
Nodes (8): ESTIMATED_ATTRIBUTE, REAL_SOURCE_GEOMETRY, SYNTHETIC_ASSET, USER_ASSUMPTION, provenance_summary, counts, total_values, user_assumption_share

### Community 161 - "counts"
Cohesion: 0.25
Nodes (8): ESTIMATED_ATTRIBUTE, REAL_SOURCE_GEOMETRY, SYNTHETIC_ASSET, USER_ASSUMPTION, provenance_summary, counts, total_values, user_assumption_share

### Community 162 - "areas.py"
Cohesion: 0.23
Nodes (11): _built(), _catalogue(), dataset(), build_graph(), _graph(), _in_sentence(), _round(), scene() (+3 more)

### Community 163 - "provenance_summary"
Cohesion: 0.29
Nodes (7): ESTIMATED_ATTRIBUTE, SYNTHETIC_ASSET, USER_ASSUMPTION, provenance_summary, counts, total_values, user_assumption_share

### Community 164 - "City.test.tsx"
Cohesion: 0.20
Nodes (5): @vitejs/plugin-react@^6.3.1, vitest@^5.1.2, ajv, @vitejs/plugin-react, vitest

### Community 165 - "end-to-end.md"
Cohesion: 0.40
Nodes (5): Recorded Demo Scenarios, FastAPI App, Simulation Engine, Frontend README, Koramangala 80ft Real Dataset

### Community 166 - "Demo script: RetrofitIQ"
Cohesion: 0.25
Nodes (7): 1. Opening (30 seconds), 2. The network (45 seconds), 3. The cascade (60 seconds), 4. Choosing upgrades (90 seconds), 5. Close (30 seconds), Demo commands, Demo script: RetrofitIQ

### Community 167 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, e2e, test

### Community 169 - "scope"
Cohesion: 0.50
Nodes (4): scope, additionalProperties, required, type

### Community 170 - "Hazard"
Cohesion: 0.28
Nodes (5): Hazard, test_explicit_intensity_overrides_depth_derived_intensity(), test_hazard_derives_intensity_from_depth_and_duration(), test_hazard_dict_exposes_resolved_values(), test_invalid_duration_is_rejected()

### Community 171 - "test_valley.py"
Cohesion: 0.15
Nodes (8): _copies(), graph(), network(), test_corridor_still_loads_as_one_file(), test_loader_refuses_a_node_declared_in_two_files(), test_loader_refuses_an_edge_to_a_missing_node(), test_loader_refuses_an_unlabelled_value_in_any_file(), test_reachability_starts_at_the_gateway()

### Community 172 - "city-simulate-response.schema.json"
Cohesion: 0.33
Nodes (5): additionalProperties, required, $schema, title, type

### Community 173 - "How the three strategies differ"
Cohesion: 0.40
Nodes (4): Fixture comparison (illustrative only), How the three strategies differ, Objective, Optimisation objective and strategy comparison

### Community 174 - "Data contract"
Cohesion: 0.50
Nodes (3): Data contract, Layers, RetrofitIQ architecture

### Community 175 - "Sensitivity testing notes"
Cohesion: 0.50
Nodes (3): Assumptions, Limitations, Sensitivity testing notes

### Community 177 - "properties"
Cohesion: 0.15
Nodes (12): additionalProperties, type, type, properties, area_id, model_version, rain_depth_mm, type (+4 more)

### Community 178 - "context.py"
Cohesion: 0.23
Nodes (5): build_context(), Context, _given(), people_served(), _weight_by_people()

### Community 179 - "properties"
Cohesion: 0.15
Nodes (13): type, minimum, type, extra_overflow_m3, people_affected, roads, summary, minimum (+5 more)

### Community 181 - "spread"
Cohesion: 0.29
Nodes (3): _catchment(), spread(), _without_water()

### Community 182 - "properties"
Cohesion: 0.17
Nodes (12): type, properties, type, type, type, asset_id, lat, lon (+4 more)

### Community 183 - "items"
Cohesion: 0.33
Nodes (9): items, items, additionalProperties, required, type, items, type, limitations (+1 more)

### Community 185 - "Dashboard.tsx"
Cohesion: 0.10
Nodes (23): ImpactHero(), go(), show(), Slider(), ProvenanceShare(), NO_3D, Safe3D, City() (+15 more)

### Community 186 - "City.test.tsx"
Cohesion: 0.29
Nodes (5): @testing-library/react@^16.3.3, answer(), catchment, result, @testing-library/react

### Community 189 - "drains"
Cohesion: 0.67
Nodes (3): minimum, type, drains

### Community 190 - "facilities"
Cohesion: 0.67
Nodes (3): minimum, type, facilities

### Community 191 - "people_served"
Cohesion: 0.67
Nodes (3): minimum, type, people_served

## Knowledge Gaps
- **19 isolated node(s):** `Backend Requirements`, `Graphify Skill`, `API Contract — RetrofitIQ`, `Bengaluru Data Sources`, `Architecture Decisions` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1264 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Hazard` connect `Hazard` to `pytest`, `load_corridor`, `Cascade Engine Internals`, `network_from_graph`, `hazard_model.py`, `Heat Cascade Integration`, `Contracts & Frontend Deps`, `optimise_upgrades`, `evaluate_heat`, `test_valley.py`, `test_city_store.py`, `Data contract`, `Frontend TS Config`, `test_optimiser_scaling.py`, `HazardResult`, `networkx`, `test_adaptation.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Heat` (e.g. with `evaluate()` and `evaluate_heat()`) actually correct?**
  _`Heat` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Backend Requirements`, `Graphify Skill`, `API Contract — RetrofitIQ` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.0936408106219427 - nodes in this community are weakly interconnected._
- **Why does `evaluate()` connect `pytest` to `load_corridor`, `Cascade Engine Internals`, `Contracts & Frontend Deps`, `Heat Cascade Integration`, `Part 2: current optimiser behaviour`, `adaptation_sim.py`, `evaluate_heat`, `Hazard`, `test_valley.py`, `How the three strategies differ`, `Backend API Tests`, `test_city_store.py`, `Frontend TS Config`, `test_optimiser_scaling.py`, `networkx`, `test_adaptation.py`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `evaluate()` (e.g. with `Hazard` and `.as_dict()`) actually correct?**
  _`evaluate()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Engine Internals` be split into smaller, more focused modules?**
  _Cohesion score 0.06994535519125683 - nodes in this community are weakly interconnected._