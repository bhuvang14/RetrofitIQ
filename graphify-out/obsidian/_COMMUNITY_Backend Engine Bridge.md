---
type: community
members: 13
---

# Backend Engine Bridge

**Members:** 13 nodes

## Members
- [[POST apisimulate service run the engine and shape the contract response. No…]] - rationale - backend/app/simulate.py
- [[Reshape the engine's step results into one full asset snapshot per step.]] - rationale - backend/app/simulate.py
- [[The single place that imports the simulation engine (never modified here).]] - rationale - backend/app/engine.py
- [[_digest()]] - code - backend/app/simulate.py
- [[_finite()]] - code - backend/app/simulate.py
- [[_frames()]] - code - backend/app/simulate.py
- [[_source_hash()]] - code - backend/app/engine.py
- [[app__init__.py]] - code - backend/app/__init__.py
- [[engine.py]] - code - backend/app/engine.py
- [[hashlib]] - concept
- [[pathlib]] - concept
- [[simulate.py]] - code - backend/app/simulate.py
- [[snapshot()]] - code - backend/app/simulate.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Backend_Engine_Bridge
SORT file.name ASC
```

## Connections to other communities
- 6 edges to [[_COMMUNITY_Backend Demo Corridor]]
- 3 edges to [[_COMMUNITY_Cascade Evaluation & Fixtures]]
- 2 edges to [[_COMMUNITY_Backend Upgrade Optimiser]]
- 2 edges to [[_COMMUNITY_Heat Model Results]]
- 2 edges to [[_COMMUNITY_FastAPI Backend Routes]]
- 2 edges to [[_COMMUNITY_Backend Request Models]]
- 1 edge to [[_COMMUNITY_Backend API Tests]]
- 1 edge to [[_COMMUNITY_Test Path Bootstrap]]
- 1 edge to [[_COMMUNITY_Geospatial Corridor Loader]]

## Top bridge nodes
- [[simulate.py]] - degree 16, connects to 6 communities
- [[engine.py]] - degree 9, connects to 4 communities
- [[pathlib]] - degree 4, connects to 3 communities
- [[_digest()]] - degree 4, connects to 2 communities
- [[_frames()]] - degree 5, connects to 1 community