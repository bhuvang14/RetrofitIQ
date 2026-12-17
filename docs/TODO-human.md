# Things that need a person

## Decisions

| Who | What | Where |
| --- | --- | --- |
| Project lead | Name the integration owner | `STATUS.md` |
| Integration owner | Approve contracts 1.1 to 1.8 and the `upgrade_ids` field (1.9 was approved on 2026-12-17) | `contracts/api.md` |
| Integration owner | Approve or reject ADR-009 to ADR-016 (still "Proposed") | `docs/decisions.md` |
| Team | Choose a licence (MIT or Apache-2.0 were suggested) and add `LICENSE`; none means others may not reuse the code | repository root |
| Reviewer | Review and merge the final pull request | GitHub |

## Needs credentials or accounts

| Who | What | Where |
| --- | --- | --- |
| Holder of an Anthropic key | Ask the live copilot a few questions, check each answer against the screen, set a spending limit. Tested only with a mocked model | `ANTHROPIC_API_KEY`, Copilot screen |
| Holder of Render and Vercel accounts | Deploy, then open the site from a phone. `render.yaml` and `vercel.json` are untried | `docs/DEPLOY.md` |

## Before presenting

| Who | What | Where |
| --- | --- | --- |
| Presenter | Rehearse on the demo laptop, online and offline, and time it | `docs/DEMO.md` |
| Presenter | Projector check: text size, map colours, map tiles and 3D buildings on the venue network | the venue |
| Karthika (pitch owner) | Update the one-page PDF | `visuals-and-pitch/pitch/PDF-UPDATE-NOTES.md` |

## Field checks and real data

| Who | What | Where |
| --- | --- | --- |
| Someone who knows the corridor | Do the flagged drains and road points match where water collects? Are the four facilities and the substation there and in use? | Dashboard, `docs/validation.md` |
| Team | Get BBMP or KSNDMC flood-prone locations or complaint records | `docs/validation.md` |
| Team | Drain sizes, levels and flow direction; power feeder records | `docs/architecture.md` |
| Team | Costs: current BBMP schedule of rates; a utility figure for the substation; published figures for nature-based measures | `docs/data-sources.md` |
| Team | Enrolment and patient numbers, with permission | `docs/data-sources.md` |
| Team | Confirm the OpenCity drain layers' licence on the dataset page (recorded as "reported public domain") | `geospatial/city/manifest.json` |

## Code follow-ups for module owners

| Who | What | Where |
| --- | --- | --- |
| Simulation-engine owner | A facility's drain link is filed with the road–drain links; the backend filters it out | `simulation-engine/src/hazard_model.py`, `network_from_graph` |
| App owner | The equity checkbox only ticks after the backend answers | `frontend/src/components/AdaptationOverview.tsx` |
