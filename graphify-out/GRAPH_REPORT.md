# Graph Report - RetrofitIQ  (2026-12-17)

## Corpus Check
- 213 files · ~157,542 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 9, .example 1, .pmtiles 1)

## Summary
- 2804 nodes · 5568 edges · 182 communities (161 shown, 21 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 125 edges (avg confidence: 0.91)
- Token cost: 27,243 input · 6,360 output

## Graph Freshness
- Built from commit: `1c702bbc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- pytest
- test_copilot.py
- load_corridor
- Cascade Engine Internals
- Contracts & Frontend Deps
- Heat Cascade Integration
- simulate.py
- networkx
- test_areas.py
- evaluate_heat
- package.json
- properties
- json
- RetrofitIQ
- Backend API Tests
- test_engine_integration.py
- Frontend TS Config
- City3D.tsx
- main.py
- App.test.tsx
- number
- AssetMap.tsx
- with
- AdaptationOverview.tsx
- Test Package Marker
- datasets.py
- Agent Workflow Doc
- Architecture Decisions
- Team Roles Doc
- properties
- copilot.py
- json
- hot_still_day.json
- parametrize
- optimise_upgrades
- capture-screenshots.mjs
- network_from_graph
- hazard_model.py
- CascadeStages.tsx
- ambulance_route
- ambulance_route
- ambulance_route
- ambulance_route
- collections
- select_upgrades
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
- RetrofitIQ — progress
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
- App.tsx
- Bengaluru Data Sources
- Architecture Decisions
- types.ts
- Frontend Entry Point
- fastapi_testclient
- RetrofitIQ README
- city.py
- Simulation Engine Requirements
- valley/manifest.json
- city-simulate-request.schema.json
- demo-rehearsal.spec.ts
- Submission checklist
- test_scenarios_api.py
- Architecture
- properties
- equity
- equity
- equity
- equity
- RateLimit
- validate_heat_config
- properties
- math
- CONSISTENCY-AUDIT.md
- properties
- services
- heat_states_from_graph
- Deploying RetrofitIQ
- Things that need a person
- VIVA-QA.md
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
- PDF-UPDATE-NOTES.md
- feature_counts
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
- Spoken demo script: RetrofitIQ (about 5 minutes)
- scripts
- scope
- Hazard
- city-simulate-response.schema.json
- Data contract
- Sensitivity testing notes
- Optimisation workflow
- properties
- properties
- spread
- properties
- items
- Dashboard.tsx
- drains
- facilities
- people_served

## God Nodes (most connected - your core abstractions)
1. `Heat` - 72 edges
2. `evaluate()` - 62 edges
3. `Hazard` - 60 edges
4. `base_graph()` - 54 edges
5. `evaluate_heat()` - 46 edges
6. `graph_with_heat_sensitive_power()` - 44 edges
7. `route_drainage()` - 43 edges
8. `Network` - 40 edges
9. `optimise_upgrades()` - 38 edges
10. `evaluate_heat()` - 33 edges

## Surprising Connections (you probably didn't know these)
- `Assumptions` --references--> `cascade_scores()`  [INFERRED]
  visuals-and-pitch/sensitivity-testing.md → simulation-engine/src/cascade_engine.py
- `Format checks` --references--> `Network`  [INFERRED]
  visuals-and-pitch/integration-checklist.md → simulation-engine/src/hazard_model.py
- `Code follow-ups for module owners` --references--> `network_from_graph()`  [INFERRED]
  docs/TODO-human.md → simulation-engine/src/hazard_model.py
- `Run checks once data arrives` --references--> `optimise_upgrades()`  [INFERRED]
  visuals-and-pitch/integration-checklist.md → simulation-engine/src/adaptation_sim.py
- `How the three strategies differ` --references--> `cascade_scores()`  [INFERRED]
  visuals-and-pitch/pitch/optimisation-objective.md → simulation-engine/src/cascade_engine.py

## Import Cycles
- 2-file cycle: `backend/app/areas.py -> backend/app/datasets.py -> backend/app/areas.py`

## Hyperedges (group relationships)
- **Core Documentation Stack** — agents, project_context, docs_architecture, docs_engineering_methodology, docs_decisions, docs_agent_workflow [INFERRED 1.00]
- **RetrofitIQ End-to-End Flow** — frontend_src_main, docs_end_to_end__ref__backend_app_main, docs_end_to_end__ref__simulation_engine [INFERRED 1.00]

## Communities (182 total, 21 thin omitted)

### Community 0 - "pytest"
Cohesion: 0.08
Nodes (40): evaluate(), test_every_drain_is_routed_and_the_water_balances(), base_graph(), graph_with_a_blocked_road(), graph_with_power_failure(), test_baseline_outage_is_counted_without_any_storm(), test_blocking_the_hospital_spur_reaches_the_hospital_too(), test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic() (+32 more)

### Community 1 - "test_copilot.py"
Cohesion: 0.15
Nodes (15): ask(), FakeClient, say(), test_a_failing_service_degrades_without_leaking_details(), test_a_refusal_is_reported(), test_an_invented_number_withholds_the_answer(), test_only_the_five_tools_are_offered(), test_replies_match_the_contract() (+7 more)

### Community 2 - "load_corridor"
Cohesion: 0.05
Nodes (40): attach_measures(), load_corridor(), load_network(), load_upgrades(), ProvenanceError, _read_payload(), validate(), _validate_effect() (+32 more)

### Community 3 - "Cascade Engine Internals"
Cohesion: 0.07
Nodes (30): _baseline_risk(), cascade_scores(), cascade_scores_by_rerun(), _run(), CascadeResult, _center_of(), _default_entry(), _direct_service_loss() (+22 more)

### Community 4 - "Contracts & Frontend Deps"
Cohesion: 0.08
Nodes (22): _effective_temperature(), heat_capacity_factor(), heat_state(), test_capacity_factor_is_monotonic_and_hits_the_configured_bounds(), test_capacity_factor_never_increases_with_temperature(), test_capacity_is_reduced_by_the_derating_factor(), test_crossing_the_stress_threshold_marks_the_asset_stressed(), test_extreme_temperatures_do_not_exceed_the_capacity_bounds() (+14 more)

### Community 5 - "Heat Cascade Integration"
Cohesion: 0.09
Nodes (28): air_quality_indicators(), aqi_band(), evaluate_scenario(), _finite(), Scenario, ScenarioResult, wind_effects(), WindEffects (+20 more)

### Community 6 - "simulate.py"
Cohesion: 0.05
Nodes (26): build_context(), Context, _given(), people_served(), _weight_by_people(), _source_hash(), accessibility(), choke_points() (+18 more)

### Community 7 - "networkx"
Cohesion: 0.09
Nodes (15): build_graph(), assemble(), build(), drain_graph(), main(), manifest(), Nearby, reaches() (+7 more)

### Community 8 - "test_areas.py"
Cohesion: 0.19
Nodes (14): response_validator(), run(), schema(), test_an_area_is_described_like_a_registered_dataset_but_not_listed(), test_it_simulates_and_its_upgrades_have_an_effect(), test_no_two_assets_are_drawn_on_top_of_each_other(), test_places_with_no_area_are_refused(), test_the_report_finds_a_route_and_lists_only_roads_as_blocked_by_drains() (+6 more)

### Community 9 - "evaluate_heat"
Cohesion: 0.07
Nodes (28): evaluate_heat(), graph_with_heat_sensitive_power(), test_a_negative_rainfall_depth_is_rejected(), test_a_non_finite_rainfall_depth_is_rejected(), test_a_true_marker_is_still_recognised_end_to_end(), test_a_valid_exposure_still_overrides_the_ambient_temperature(), test_an_asset_can_override_its_own_exposure(), test_an_undamaged_run_reports_no_derating_in_either_field() (+20 more)

### Community 10 - "package.json"
Cohesion: 0.13
Nodes (21): devDependencies, ajv@^8.20.0, jsdom@^31.3.0, @testing-library/react@^16.3.3, @types/leaflet@^1.9.23, @types/react@^19.3.4, @types/react-dom@^19.3.0, typescript@^7.0.2 (+13 more)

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
Cohesion: 0.12
Nodes (10): asset_temperature_c(), _clamp_factor(), _finite_float(), _flag_is_true(), HeatAssetResult, HeatResult, _is_graph_like(), _is_upgraded() (+2 more)

### Community 17 - "City3D.tsx"
Cohesion: 0.06
Nodes (50): at(), Building, centre(), chain(), changes(), circle(), City3D(), clamp() (+42 more)

### Community 18 - "main.py"
Cohesion: 0.06
Nodes (23): _area_entry(), area_scene(), area_spread(), areas(), ask_copilot(), built_area(), city_provenance(), city_simulate() (+15 more)

### Community 19 - "App.test.tsx"
Cohesion: 0.08
Nodes (21): react-dom@^19.3.1, AREA, CATALOGUE, COPILOT, fetchMock, go(), open(), ready() (+13 more)

### Community 20 - "number"
Cohesion: 0.15
Nodes (32): AssetDetail(), describe(), CategoryTag(), Comparison(), CostCheck(), Props, SUMMARY, Portfolios() (+24 more)

### Community 21 - "AssetMap.tsx"
Cohesion: 0.11
Nodes (28): Props, AssetList(), AssetMap(), Legend(), Props, useOnline(), Box, CorridorMap() (+20 more)

### Community 22 - "with"
Cohesion: 0.10
Nodes (22): run, defaults, runs-on, steps, jobs, frontend, python, name (+14 more)

### Community 23 - "AdaptationOverview.tsx"
Cohesion: 0.24
Nodes (10): AdaptationOverview(), Chart(), path(), x(), y(), lossOf(), Point, Props (+2 more)

### Community 24 - "Test Package Marker"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 25 - "datasets.py"
Cohesion: 0.08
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
Cohesion: 0.09
Nodes (17): _converse(), CopilotUnavailable, _figures(), make_client(), _reply(), _schema(), status(), _tool() (+9 more)

### Community 31 - "json"
Cohesion: 0.09
Nodes (14): write(), as_json(), page(), record(), request_for(), _section(), _table(), main() (+6 more)

### Community 32 - "hot_still_day.json"
Cohesion: 0.10
Nodes (20): active_hazards, assumptions, cascade_events, after, baseline, choke_points, comparison, dataset_version (+12 more)

### Community 33 - "parametrize"
Cohesion: 0.13
Nodes (13): is_heat_sensitive(), test_a_falsey_marker_never_enables_the_heat_rule(), test_a_missing_marker_is_not_heat_sensitive(), test_a_non_numeric_rainfall_depth_is_rejected(), test_an_unreadable_marker_is_not_treated_as_an_opt_in(), test_documented_false_spellings_disable_the_marker(), test_documented_true_spellings_enable_the_marker(), test_evaluate_heat_rejects_a_bad_network() (+5 more)

### Community 34 - "optimise_upgrades"
Cohesion: 0.05
Nodes (67): apply_upgrades(), benefit_per_rupee(), best_plan(), cheapest_first(), _check_budget(), compare_strategies(), _evaluate_plan(), _fits() (+59 more)

### Community 35 - "capture-screenshots.mjs"
Cohesion: 0.21
Nodes (10): go(), guide, launch, OUT, preset(), shot(), SIZE, video (+2 more)

### Community 36 - "network_from_graph"
Cohesion: 0.11
Nodes (13): network_from_graph(), test_adapter_accepts_a_road_link_declared_in_either_direction(), test_adapter_defaults_capacity_and_storage_when_absent(), test_adapter_reads_the_layers_and_the_chain(), test_catchment_inflow_equals_total_runoff_on_a_single_chained_system(), test_mass_balance_holds_for_every_drain(), test_mass_balance_holds_for_the_whole_catchment(), test_mass_balance_with_a_collapsed_drain() (+5 more)

### Community 37 - "hazard_model.py"
Cohesion: 0.08
Nodes (31): Drain, _effective_capacity(), failed_drains_from_graph(), failed_power_nodes(), _is_protected(), Network, _order_by_downstream(), peak_flow_m3s() (+23 more)

### Community 38 - "CascadeStages.tsx"
Cohesion: 0.83
Nodes (3): CascadeStages(), failed(), Net()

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

### Community 43 - "collections"
Cohesion: 0.23
Nodes (3): of_graph(), of_labels(), summarise()

### Community 44 - "select_upgrades"
Cohesion: 0.14
Nodes (7): select_upgrades(), Selection, _plan(), run_sensitivity(), record(), ScenarioError, _select()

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

### Community 69 - "RetrofitIQ — progress"
Cohesion: 0.33
Nodes (5): Current: final completion pass (branch `chore/final-completion`, not merged), Decisions and assumptions (as recorded then), Earlier: hackathon finishing tasks (merged in pull request #10), Provenance mapping, RetrofitIQ — progress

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
Cohesion: 0.22
Nodes (6): Agent Workflow, Team Roles and File Ownership, Developer tooling in this repository, Secrets, Data Provenance Register, RetrofitIQ — Shared Development Status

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
Cohesion: 0.17
Nodes (7): build(), main(), near_drains(), cell_of(), pack(), unpack(), within()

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
Nodes (9): build(), Topology, assert_same(), random_network(), test_blocking_the_entry_cuts_off_everything_else(), test_no_entry_means_no_topology(), test_same_scores_on_every_dataset(), test_same_scores_on_random_networks() (+1 more)

### Community 107 - "App.tsx"
Cohesion: 0.08
Nodes (50): API_BASE, askCopilot(), call(), copilotStatus(), getArea(), getCatalogue(), getCityCatchments(), getScene() (+42 more)

### Community 110 - "types.ts"
Cohesion: 0.06
Nodes (33): applyPreset(), BOUNDS, buildRequest(), validate(), check(), FACILITY_TYPES, text(), Accessibility (+25 more)

### Community 112 - "fastapi_testclient"
Cohesion: 0.23
Nodes (6): assert_shape(), test_a_body_that_cannot_be_parsed(), test_an_unknown_path_and_a_wrong_method(), post(), test_large_catalogues_switch_to_greedy_and_say_so(), test_small_catalogues_are_searched_exhaustively()

### Community 114 - "city.py"
Cohesion: 0.05
Nodes (33): catalogue(), compute(), dataset_version(), _label(), _labels(), ledger(), load_run(), _nearest_road() (+25 more)

### Community 117 - "valley/manifest.json"
Cohesion: 0.20
Nodes (9): area_id, assumed_attributes_synthetic_flag, bbox_south_west_north_east, feature_counts, critical_service, drainage, power, road (+1 more)

### Community 118 - "city-simulate-request.schema.json"
Cohesion: 0.08
Nodes (24): additionalProperties, pattern, type, exclusiveMinimum, maximum, type, properties, catchment_id (+16 more)

### Community 119 - "demo-rehearsal.spec.ts"
Cohesion: 0.28
Nodes (4): go(), MODES, preset(), simulated()

### Community 120 - "Submission checklist"
Cohesion: 0.33
Nodes (5): Demo laptop, If deployed, Links and files, Say out loud, Submission checklist

### Community 121 - "test_scenarios_api.py"
Cohesion: 0.19
Nodes (20): load(), metric(), post(), request(), run(), test_active_hazards_follow_the_inputs(), test_air_quality_changes_indicators_only(), test_ambulance_route_before_and_after() (+12 more)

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
Nodes (15): build(), catchment_groups(), main(), outlet_of(), route(), within(), write_store(), dumps() (+7 more)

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
Nodes (9): 1. Backend (Render), 2. Frontend (Vercel), 3. Connect them, Before sharing a public link, Check a production build locally, City map, Deploying RetrofitIQ, Environment variables (+1 more)

### Community 137 - "Things that need a person"
Cohesion: 0.29
Nodes (6): Before presenting, Code follow-ups for module owners, Decisions, Field checks and real data, Needs credentials or accounts, Things that need a person

### Community 139 - "Pitch cheat-sheet"
Cohesion: 0.33
Nodes (5): Each number and its assumptions, Headline result, Other results to have ready, Pitch cheat-sheet, The judging criteria

### Community 140 - "Validation status"
Cohesion: 0.40
Nodes (4): Comparison with the model, Not obtained, Public reports found, Validation status

### Community 141 - "vercel.json"
Cohesion: 0.40
Nodes (4): buildCommand, installCommand, outputDirectory, $schema

### Community 142 - "test_city_store.py"
Cohesion: 0.33
Nodes (7): graph_of(), test_a_catchment_loads_with_full_provenance(), test_fast_scoring_matches_on_a_real_catchment(), test_no_facility_is_cut_off_without_rain(), test_the_store_is_read_only(), test_unknown_catchment_and_foreign_drain_are_refused(), test_upstream_closure_routes_the_same_as_the_whole_catchment()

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

### Community 151 - "feature_counts"
Cohesion: 0.15
Nodes (12): area_id, assumed_attributes_synthetic_flag, dataset_version, feature_counts, catchments, drains, facilities, roads (+4 more)

### Community 153 - "area.py"
Cohesion: 0.12
Nodes (4): build(), _reaches(), scene(), UnknownArea

### Community 154 - "AreaMap.tsx"
Cohesion: 0.19
Nodes (16): AreaMap(), collection(), feature(), LonLat, only(), Props, Shape, Tag (+8 more)

### Community 155 - "Running RetrofitIQ end to end"
Cohesion: 0.22
Nodes (9): Datasets, Endpoints, Environment variables, Example, Known limitations, Running RetrofitIQ end to end, Start the backend, Start the frontend (+1 more)

### Community 156 - "@playwright/test"
Cohesion: 0.11
Nodes (9): SCREENS, BLANK, FIRST_RUN, BLANK_TILE, BLANK_TILE, @playwright/test@^1.66.0, api, errors (+1 more)

### Community 157 - "dependencies"
Cohesion: 0.33
Nodes (6): dependencies, leaflet@^1.9.4, maplibre-gl@^6.22.0, pmtiles@^4.5.0, react@^19.3.1, pmtiles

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
Cohesion: 0.13
Nodes (8): @vitejs/plugin-react@^6.3.1, vitest@^5.1.2, answer(), catchment, result, ajv, @vitejs/plugin-react, vitest

### Community 165 - "end-to-end.md"
Cohesion: 0.40
Nodes (5): Recorded Demo Scenarios, FastAPI App, Simulation Engine, Frontend README, Koramangala 80ft Real Dataset

### Community 166 - "Spoken demo script: RetrofitIQ (about 5 minutes)"
Cohesion: 0.25
Nodes (7): 1. Opening (30 s) — Home, 2. The storm (75 s) — Dashboard, 3. Numbers (60 s) — Scenario simulator, preset "Heavy rain", then Adaptation, 4. Nature-based and equity (45 s) — Adaptation, 5. Why, and what next door (60 s) — Dependencies, City map, 6. Close (30 s) — Impact report, Spoken demo script: RetrofitIQ (about 5 minutes)

### Community 167 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, e2e, test

### Community 169 - "scope"
Cohesion: 0.50
Nodes (4): scope, additionalProperties, required, type

### Community 170 - "Hazard"
Cohesion: 0.21
Nodes (7): Hazard, test_reachability_starts_at_the_gateway(), test_explicit_intensity_overrides_depth_derived_intensity(), test_hazard_derives_intensity_from_depth_and_duration(), test_hazard_dict_exposes_resolved_values(), test_invalid_duration_is_rejected(), test_multi_graphs_are_rejected_on_the_rainfall_path_too()

### Community 172 - "city-simulate-response.schema.json"
Cohesion: 0.33
Nodes (5): additionalProperties, required, $schema, title, type

### Community 174 - "Data contract"
Cohesion: 0.50
Nodes (3): Data contract, Layers, RetrofitIQ architecture

### Community 175 - "Sensitivity testing notes"
Cohesion: 0.50
Nodes (3): Assumptions, Limitations, Sensitivity testing notes

### Community 177 - "properties"
Cohesion: 0.15
Nodes (12): additionalProperties, type, type, properties, area_id, model_version, rain_depth_mm, type (+4 more)

### Community 179 - "properties"
Cohesion: 0.15
Nodes (13): type, minimum, type, extra_overflow_m3, people_affected, roads, summary, minimum (+5 more)

### Community 182 - "properties"
Cohesion: 0.17
Nodes (12): type, properties, type, type, type, asset_id, lat, lon (+4 more)

### Community 183 - "items"
Cohesion: 0.33
Nodes (9): items, items, additionalProperties, required, type, items, type, limitations (+1 more)

### Community 185 - "Dashboard.tsx"
Cohesion: 0.14
Nodes (16): picture(), City3D, ImpactHero(), go(), show(), Slider(), NO_3D, Safe3D (+8 more)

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1295 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `base_graph()` connect `pytest` to `optimise_upgrades`, `network_from_graph`, `hazard_model.py`, `Contracts & Frontend Deps`, `heat_states_from_graph`, `networkx`, `evaluate_heat`, `test_topology_scores.py`, `Backend API Tests`, `HazardResult`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Heat` (e.g. with `evaluate()` and `evaluate_heat()`) actually correct?**
  _`Heat` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Backend Requirements`, `Graphify Skill`, `API Contract — RetrofitIQ` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.07923497267759563 - nodes in this community are weakly interconnected._
- **Why does `HazardResult` connect `HazardResult` to `Cascade Engine Internals`, `hazard_model.py`?**
  _High betweenness centrality (0.005) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `evaluate()` (e.g. with `Hazard` and `.as_dict()`) actually correct?**
  _`evaluate()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_copilot.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14516129032258066 - nodes in this community are weakly interconnected._