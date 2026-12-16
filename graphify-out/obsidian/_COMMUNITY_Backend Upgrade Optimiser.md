---
type: community
members: 7
---

# Backend Upgrade Optimiser

**Members:** 7 nodes

## Members
- [[Pick the affordable set with the lowest score; equal scores go to the cheaper…]] - rationale - backend/app/optimiser.py
- [[Selection]] - code - backend/app/optimiser.py
- [[Stand-in for the adaptation optimiser. To plug in the real one, replace…]] - rationale - backend/app/optimiser.py
- [[dataclasses]] - concept
- [[optimiser.py]] - code - backend/app/optimiser.py
- [[select_upgrades()]] - code - backend/app/optimiser.py
- [[test_optimiser_prefers_cheaper_set_when_no_better()]] - code - backend/tests/test_api.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Backend_Upgrade_Optimiser
SORT file.name ASC
```

## Connections to other communities
- 3 edges to [[_COMMUNITY_Backend API Tests]]
- 2 edges to [[_COMMUNITY_Backend Engine Bridge]]
- 2 edges to [[_COMMUNITY_Adaptation Optimiser]]
- 1 edge to [[_COMMUNITY_Backend Demo Corridor]]
- 1 edge to [[_COMMUNITY_Hazard Model Core]]
- 1 edge to [[_COMMUNITY_Geospatial Corridor Loader]]
- 1 edge to [[_COMMUNITY_Cascade Engine Internals]]
- 1 edge to [[_COMMUNITY_Heat Model Results]]

## Top bridge nodes
- [[optimiser.py]] - degree 8, connects to 4 communities
- [[dataclasses]] - degree 5, connects to 4 communities
- [[select_upgrades()]] - degree 7, connects to 3 communities
- [[test_optimiser_prefers_cheaper_set_when_no_better()]] - degree 2, connects to 1 community