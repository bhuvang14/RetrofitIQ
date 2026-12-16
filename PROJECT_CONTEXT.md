# RetrofitIQ — Project Context

## Hackathon

- Event: CODE4CLIMATE, 24-hour campus hackathon.
- Selected statement: Problem Statement 7 — Climate-Resilient Infrastructure and Urban Planning.
- Product name/repository: RetrofitIQ.
- Product positioning: Climate-Resilient Infrastructure Intelligence.
- Intended demo location: one selected Bengaluru neighbourhood or micro-area, chosen only after checking actual dataset overlap and network quality.

## Challenge summary

Urban roads, stormwater drainage, public facilities and other assets are interdependent. Climate hazards can stress infrastructure and local disruptions can cascade into wider service-access consequences. The challenge asks for climate-stress modelling, cascading-failure analysis and evaluation of adaptation options.

## Instructor's demonstration guidance

A complete production-ready product is not required. A meaningful proof of concept using a live prototype, model, simulation, dashboard or sample output is acceptable. Scope may focus on one neighbourhood, locality, network or scenario. Public datasets, APIs, open-source tools, sample data and clearly labelled simulated data are allowed. Teams must distinguish estimates/simulations, acknowledge external resources and explain the problem, approach, working elements, environmental value and future development. Judging includes relevance, originality, implementation, reasoning, scalability and clarity.

## Recommended product definition

RetrofitIQ is a scenario-analysis proof of concept that uses available urban geospatial information and explicitly labelled model assumptions to estimate how a selected rainfall event could stress a simplified drainage network, affect linked road links and change access to selected public facilities. A planner can compare candidate adaptations against a fixed baseline. An AI copilot can invoke approved tools and explain the resulting structured data.

## Product philosophy

**Engineering comes first. AI makes the engineering accessible and intelligent.** The simulation and network algorithms calculate outputs. The AI interprets user intent, invokes allow-listed functions, and explains returned values with scenario/run references. The application is one integrated website; dashboard, map, simulator, analysis, intervention planner, copilot and reports are workspaces over the same data model, not separate applications.

## P0 vertical slice

1. Load one documented geographic study area with stable feature/asset IDs.
2. Show road geometry, published drainage context where available, and selected public facilities.
3. Accept a user-defined rainfall event with units and provenance class.
4. Estimate runoff and route volume through a small explicitly directed drainage model with declared capacities/storage assumptions.
5. Use explicit cross-system links and a visible threshold to flag a **modelled road-disruption proxy**.
6. Calculate before/after road-network reachability to selected facilities.
7. Apply one adaptation to a copy of the scenario and compare against the unchanged baseline.
8. Show assumptions, warnings, sources and limitations alongside results.
9. Add AI tool calling only after the deterministic workflow works.

## Explicitly out of scope for the 24-hour P0

- City-wide coverage.
- Multiple fully implemented hazards.
- Calibrated flood prediction or validated flood depth.
- Full 1D/2D hydrodynamics or a claim of SWMM-equivalent modelling.
- Live sensors/alerts or municipal operational deployment.
- Autonomous AI edits to source infrastructure.
- Production microservices, complex asynchronous queues or mandatory PostGIS setup.
- Unsupported claims about population exposure, emergency response times or financial savings.

## Data honesty vocabulary

- `REAL_SOURCE_GEOMETRY`: geometry from a documented source.
- `ESTIMATED_ATTRIBUTE`: published/derived estimate not field-verified.
- `SYNTHETIC_ASSET`: generated example asset used in a prototype.
- `USER_ASSUMPTION`: user/team-selected parameter such as drain capacity or rainfall profile.
- `MODELLED_OUTPUT`: deterministic value calculated by the prototype under declared inputs.

## Current repository situation at bootstrap preparation

The initial GitHub repository contained only a scaffold commit and empty placeholder files. It had a `frontend/`, `simulation-engine/`, `contracts/`, `scripts/` and `visuals-and-pitch/` layout, but no implementation. This bootstrap package adds shared engineering instructions, documentation and contracts. It does not claim the application is implemented or runnable.

## Success standard

A judge must be able to inspect a real map/data source, configure a documented scenario, run deterministic calculations, inspect affected asset IDs and graph consequences, apply an intervention, compare runs, and understand which outputs are real, assumed or modelled. Repeating the same dataset version + scenario + model version should reproduce the same result within stated tolerance.
