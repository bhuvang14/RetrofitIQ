# Graph Report - RetrofitIQ  (2026-12-16)

## Corpus Check
- 78 files · ~30,574 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 8, .example 1, .ini 1)

## Summary
- 617 nodes · 1247 edges · 37 communities (30 shown, 7 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 61 edges (avg confidence: 0.92)
- Token cost: 2,089 input · 2,775 output

## Graph Freshness
- Built from commit: `169473c4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_hazard_model.py
- Cascade Simulation Engine
- DrainResult
- OpenCode Agent Config
- base_graph
- App.tsx
- package.json
- adaptation_sim.py
- main.py
- loader.py
- test_api.py
- Graphify Agent Instructions
- Test Path Bootstrap
- RetrofitIQ — Shared Development Status
- simulate.py
- compilerOptions
- Engineering Methodology and Model Boundary
- RetrofitIQ — Project Context
- run_simulation
- models.py
- Three-Laptop Agent Workflow
- Architecture Decision Records
- select_upgrades
- API Contract — RetrofitIQ
- Architecture — RetrofitIQ
- task.md
- pull_request_template.md
- Bengaluru Data Sources and Data-Readiness Procedure
- bug_report.md
- Applying the RetrofitIQ bootstrap package
- POST /api/simulate
- Team Roles and File Ownership
- CLAUDE.md
- scripts/README.md

## God Nodes (most connected - your core abstractions)
1. `evaluate()` - 45 edges
2. `base_graph()` - 45 edges
3. `Hazard` - 40 edges
4. `pytest` - 40 edges
5. `route_drainage()` - 37 edges
6. `Network` - 36 edges
7. `network_from_graph()` - 27 edges
8. `_step_t2()` - 17 edges
9. `graph_with_empty_roads()` - 17 edges
10. `App()` - 15 edges

## Surprising Connections (you probably didn't know these)
- `The corridor` --references--> `network_from_graph()`  [INFERRED]
  geospatial/README.md → simulation-engine/src/hazard_model.py
- `Files` --references--> `Network`  [INFERRED]
  geospatial/README.md → simulation-engine/src/hazard_model.py
- `build_graph()` --calls--> `networkx`  [EXTRACTED]
  backend/app/corridor.py → simulation-engine/requirements.txt
- `What exists` --references--> `select_upgrades()`  [INFERRED]
  backend/README.md → backend/app/optimiser.py
- `load_corridor()` --calls--> `networkx`  [EXTRACTED]
  geospatial/loader.py → simulation-engine/requirements.txt

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Simulation Engine Tech Stack** — fastapi, uvicorn, pydantic, networkx, pytest, httpx [INFERRED 0.90]

## Communities (37 total, 7 thin omitted)

### Community 0 - "test_hazard_model.py"
Cohesion: 0.05
Nodes (46): blocked_roads(), Drain, _effective_capacity(), failed_drains_from_graph(), failed_power_nodes(), Hazard, _is_protected(), Network (+38 more)

### Community 1 - "Cascade Simulation Engine"
Cohesion: 0.08
Nodes (22): _baseline_risk(), cascade_scores(), _run(), CascadeResult, _center_of(), _default_entry(), _edge_segments(), _facility_drain() (+14 more)

### Community 3 - "OpenCode Agent Config"
Cohesion: 0.09
Nodes (21): models, name, npm, options, name, name, name, name (+13 more)

### Community 4 - "base_graph"
Cohesion: 0.08
Nodes (44): pytest, _direct_service_loss(), evaluate(), facility_priority(), base_graph(), graph_with_a_blocked_road(), graph_with_empty_roads(), graph_with_power_failure() (+36 more)

### Community 5 - "App.tsx"
Cohesion: 0.09
Nodes (41): EXAMPLE, looksComplete(), simulate(), SimulateError, USE_MOCK, App(), run(), show() (+33 more)

### Community 6 - "package.json"
Cohesion: 0.06
Nodes (35): dependencies, react@^19.3.1, react-dom@^19.3.1, devDependencies, ajv@^8.20.0, jsdom@^31.3.0, @testing-library/react@^16.3.3, @types/react@^19.3.4 (+27 more)

### Community 7 - "adaptation_sim.py"
Cohesion: 0.15
Nodes (12): apply_upgrades(), cheapest_first(), compare_strategies(), _evaluate_plan(), _fits(), _greedy(), highest_direct_risk_first(), optimise_upgrades() (+4 more)

### Community 8 - "main.py"
Cohesion: 0.15
Nodes (5): _error(), health(), invalid_request(), simulate(), SimulateRequest

### Community 9 - "loader.py"
Cohesion: 0.13
Nodes (13): load_corridor(), load_network(), load_upgrades(), ProvenanceError, _read_payload(), validate(), Costs, Files (+5 more)

### Community 10 - "test_api.py"
Cohesion: 0.21
Nodes (11): load(), metrics(), request(), run(), test_budget_changes_the_selection(), test_invalid_input_is_rejected(), test_nan_is_rejected(), test_rainfall_changes_the_result() (+3 more)

### Community 11 - "Graphify Agent Instructions"
Cohesion: 0.50
Nodes (4): graphify, graphify-out/graph.json, graphify-out/GRAPH_REPORT.md, graphify-out/wiki/index.md

### Community 15 - "RetrofitIQ — Shared Development Status"
Cohesion: 0.20
Nodes (8): Active blockers, Baseline status, Branch plan after foundation merge, Current P0 milestone, Current phase, Latest merged commit, Next action, RetrofitIQ — Shared Development Status

### Community 17 - "simulate.py"
Cohesion: 0.21
Nodes (4): _source_hash(), _digest(), _finite(), _frames()

### Community 18 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, jsx, lib, module, moduleResolution, noEmit, resolveJsonModule, skipLibCheck (+4 more)

### Community 19 - "Engineering Methodology and Model Boundary"
Cohesion: 0.17
Nodes (11): 10. Required validation tests, 1. Model boundary, 2. Inputs and units, 3. Rational Method: peak runoff screening estimate, 4. Event runoff volume, 5. Simplified drainage bucket balance, 6. Drainage graph construction rules, 7. Infrastructure dependency model (+3 more)

### Community 20 - "RetrofitIQ — Project Context"
Cohesion: 0.17
Nodes (11): Challenge summary, Current repository situation at bootstrap preparation, Data honesty vocabulary, Explicitly out of scope for the 24-hour P0, Hackathon, Instructor's demonstration guidance, P0 vertical slice, Product philosophy (+3 more)

### Community 21 - "run_simulation"
Cohesion: 0.25
Nodes (7): _attribute(), build_graph(), network_block(), _metrics(), run_simulation(), evaluate(), score()

### Community 22 - "models.py"
Cohesion: 0.20
Nodes (6): Rainfall, _Strict, fastapi, httpx, pydantic, uvicorn

### Community 23 - "Three-Laptop Agent Workflow"
Cohesion: 0.20
Nodes (9): 30-minute agent evaluation, End-of-task checklist, Fallback, Pull request rules, Shared contract freeze, Start-of-task checklist (every laptop), Synchronisation cadence, The shared workspace model (+1 more)

### Community 24 - "Architecture Decision Records"
Cohesion: 0.20
Nodes (9): ADR-001 — One integrated application, ADR-002 — Engineering calculations are deterministic, ADR-003 — One rainfall vertical slice first, ADR-004 — Screening model, not calibrated flood prediction, ADR-005 — Local versioned dataset and lightweight persistence first, ADR-006 — One source of truth for contracts and IDs, ADR-007 — Human-controlled integration, ADR-008 — AI is optional to the engineering core (+1 more)

### Community 25 - "select_upgrades"
Cohesion: 0.22
Nodes (7): select_upgrades(), Selection, Backend — RetrofitIQ, Boundaries, Run, What exists, test_optimiser_prefers_cheaper_set_when_no_better()

### Community 26 - "API Contract — RetrofitIQ"
Cohesion: 0.25
Nodes (7): API Contract — RetrofitIQ, Compare scenarios, Copilot, Create scenario, Errors, Minimum endpoints, Run scenario

### Community 27 - "Architecture — RetrofitIQ"
Cohesion: 0.25
Nodes (7): Architecture decision, Architecture — RetrofitIQ, Logical architecture, Module boundaries, Reliability fallback, Runtime architecture, Shared source of truth

### Community 28 - "task.md"
Cohesion: 0.25
Nodes (7): Acceptance criteria, Assumptions and limitations, Context and dependencies, Inputs and outputs, Objective, Owner / module, Tests and verification

### Community 29 - "pull_request_template.md"
Cohesion: 0.25
Nodes (7): Contract compatibility, Data and engineering honesty, Integration, Ownership / module, Screenshots / sample output, Summary, Validation

### Community 30 - "Bengaluru Data Sources and Data-Readiness Procedure"
Cohesion: 0.29
Nodes (6): Area selection gate, Bengaluru Data Sources and Data-Readiness Procedure, Candidate sources to verify, Do not select the study area by reputation alone, Rainfall resolution warning, Required manifest

### Community 31 - "bug_report.md"
Cohesion: 0.29
Nodes (6): Environment, Expected behaviour, Logs or screenshots, Relevant assumptions or provenance, Steps to reproduce, What happened?

### Community 32 - "Applying the RetrofitIQ bootstrap package"
Cohesion: 0.50
Nodes (3): Applying the RetrofitIQ bootstrap package, Important, Safe application workflow (PowerShell)

### Community 33 - "POST /api/simulate"
Cohesion: 0.50
Nodes (3): Errors, POST /api/simulate, Status and open points

### Community 34 - "Team Roles and File Ownership"
Cohesion: 0.50
Nodes (3): Git branches after the foundation is merged, Ownership rules, Team Roles and File Ownership

## Knowledge Gaps
- **5 isolated node(s):** `graphify-out/graph.json`, `graphify-out/GRAPH_REPORT.md`, `graphify-out/wiki/index.md`, `httpx`, `uvicorn`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 288 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `pytest` connect `base_graph` to `test_hazard_model.py`, `test_api.py`, `models.py`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `evaluate()` (e.g. with `Hazard` and `.as_dict()`) actually correct?**
  _`evaluate()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `graphify-out/graph.json`, `graphify-out/GRAPH_REPORT.md`, `graphify-out/wiki/index.md` to the rest of the system?**
  _5 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_hazard_model.py` be split into smaller, more focused modules?**
  _Cohesion score 0.052795031055900624 - nodes in this community are weakly interconnected._
- **Why does `evaluate()` connect `base_graph` to `test_hazard_model.py`, `Cascade Simulation Engine`, `adaptation_sim.py`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `base_graph()` (e.g. with `test_repeatability.py` and `test_asset_states_are_always_one_of_three()`) actually correct?**
  _`base_graph()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Cascade Simulation Engine` be split into smaller, more focused modules?**
  _Cohesion score 0.08233117483811286 - nodes in this community are weakly interconnected._