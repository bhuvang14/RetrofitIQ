---
type: community
members: 29
---

# Geospatial Corridor Loader

**Members:** 29 nodes

## Members
- [[Any_3]] - code
- [[Central thresholds for the deterministic hazard + cascade model. Every number…]] - rationale - simulation-engine/src/config.py
- [[Check that every node, edge and attribute carries a provenance class. Raises…]] - rationale - geospatial/loader.py
- [[Check the heat constants are internally consistent, else raise. The heat rule…]] - rationale - simulation-engine/src/config.py
- [[Geospatial demo data a small Bengaluru corridor and its loaders. See…]] - rationale - geospatial/__init__.py
- [[Graph_2]] - code
- [[Load the Bengaluru corridor dataset into a layered ``networkx`` graph. The…]] - rationale - geospatial/loader.py
- [[Load the upgrade catalogue (``upgrades.json``).]] - rationale - geospatial/loader.py
- [[Path]] - code
- [[ProvenanceError]] - code - geospatial/loader.py
- [[Raised when a value in the dataset has no (valid) provenance class.]] - rationale - geospatial/loader.py
- [[Return the corridor as a ``hazard_model.Network`` routing catalogue. Thin…]] - rationale - geospatial/loader.py
- [[Return the corridor as a layered ``networkx.Graph``. The result is ready for…]] - rationale - geospatial/loader.py
- [[Validate the heat constants as they are currently configured. Separate from…]] - rationale - simulation-engine/src/config.py
- [[ValueError]] - code
- [[_read_payload()]] - code - geospatial/loader.py
- [[assert_heat_config()]] - code - simulation-engine/src/config.py
- [[config.py]] - code - simulation-engine/src/config.py
- [[geospatial__init__.py]] - code - geospatial/__init__.py
- [[load_corridor()]] - code - geospatial/loader.py
- [[load_network()]] - code - geospatial/loader.py
- [[load_upgrades()]] - code - geospatial/loader.py
- [[loader.py]] - code - geospatial/loader.py
- [[test_the_configuration_validator_accepts_the_documented_defaults()]] - code - simulation-engine/tests/test_heat.py
- [[test_the_live_heat_configuration_satisfies_its_invariants()]] - code - simulation-engine/tests/test_heat.py
- [[test_the_validator_reads_the_live_constants_by_default()]] - code - simulation-engine/tests/test_heat.py
- [[typing]] - concept
- [[validate()]] - code - geospatial/loader.py
- [[validate_heat_config()]] - code - simulation-engine/src/config.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Geospatial_Corridor_Loader
SORT file.name ASC
```

## Connections to other communities
- 7 edges to [[_COMMUNITY_Cascade Evaluation & Fixtures]]
- 4 edges to [[_COMMUNITY_Hazard Model Core]]
- 4 edges to [[_COMMUNITY_Heat Derating & Tests]]
- 2 edges to [[_COMMUNITY_Cascade Engine Internals]]
- 2 edges to [[_COMMUNITY_Heat Model Results]]
- 1 edge to [[_COMMUNITY_Heat Sensitivity Rules]]
- 1 edge to [[_COMMUNITY_Adaptation Optimiser]]
- 1 edge to [[_COMMUNITY_Backend Request Models]]
- 1 edge to [[_COMMUNITY_Backend Upgrade Optimiser]]
- 1 edge to [[_COMMUNITY_Backend Engine Bridge]]

## Top bridge nodes
- [[typing]] - degree 8, connects to 6 communities
- [[config.py]] - degree 11, connects to 5 communities
- [[loader.py]] - degree 12, connects to 2 communities
- [[load_corridor()]] - degree 9, connects to 1 community
- [[validate_heat_config()]] - degree 7, connects to 1 community