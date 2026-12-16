# Things that need a person

## Decisions

- [ ] Name the integration owner (`STATUS.md`).
- [ ] Approve API contracts 1.1 to 1.6 and the `upgrade_ids` request field.
- [ ] Approve or reject ADR-009 to ADR-013 in `docs/decisions.md` (still "Proposed").
- [ ] Choose a licence and add `LICENSE`. There is none, so others have no permission to reuse the code. Keep the OpenStreetMap (ODbL) and OpenCity attribution whatever is chosen.
- [ ] Review branch `feat/hackathon-finish`, then push and merge it.
- [ ] Decide what to do with the earlier open pull request (#3).

## Needs credentials

- [ ] Run the copilot against the live model with a real `ANTHROPIC_API_KEY`: ask a few questions, check each answer against the screen, and set a spending limit. It has only been tested with a mocked client.
- [ ] Deploy the API and site (`docs/DEPLOY.md`). `render.yaml` and `vercel.json` are untried. Set `RETROFITIQ_DEMO_TOKEN` on anything public.

## Before presenting

- [ ] Capture the screenshots and GIF (instructions in `README.md`).
- [ ] Update the screenshots in the submission PDF, which predate these changes.
- [ ] Rehearse `docs/DEMO.md` on a clean laptop, once online and once offline.
- [ ] Check the dashboard on the projector: text size, map colours, and that street map tiles load on the venue network.

## Sources not found or not verified

| Item | State now | What would settle it |
| --- | --- | --- |
| Substation hardening cost | Assumed, Rs 32 lakh (16 to 64) | A utility or schedule-of-rates figure |
| Nature-based costs and effects | Assumed | Published Indian figures or a site study |
| People relying on each facility | Assumed by service type | Enrolment and patient numbers, with permission |
| Drain upgrade cost | City-wide averages from news reports, not inflation-adjusted | The current BBMP schedule of rates and a drain design |
| Flood-prone points near 80 Feet Road | No precise public list retrieved | BBMP or KSNDMC flood-prone point data (`docs/validation.md`) |
| A Deccan Herald article | The site refused the request (HTTP 403), so it is not used | Read it in a browser and add it to `docs/validation.md` if relevant |

## Local knowledge and field checks

- [ ] Someone who knows the corridor: do the flagged drains and road points match where water collects?
- [ ] Check that the four facilities and the substation are where the map puts them and still in use.
- [ ] Survey drain sizes and flow direction; get power feeder information.
