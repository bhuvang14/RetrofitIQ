# Likely judge questions

Short answers, each with where to check it. "Modelled" always means: calculated from assumed engineering values.

**1. How accurate is it?**
We do not know. It has not been validated against observed floods, levels or closures. (`docs/validation.md`)

**2. Did you calibrate it?**
No. No rain-gauge or water-logging records were available. (`docs/validation.md`, `docs/architecture.md` "Replacing assumptions")

**3. You checked against flood reports. What did you find?**
Inconclusive. Public reports name neighbourhoods or a 500 m radius that contains almost the whole corridor, so they can neither support nor refute it. (`docs/validation.md`)

**4. Why an overflow proxy and not flood depth?**
Depth needs terrain at street scale, drain sections and levels, which we do not have. So we report water over a drain's assumed capacity and flag a linked road above 30 m³. (`docs/engineering-methodology.md` §8, `simulation-engine/src/config.py`)

**5. How is runoff calculated?**
Volume = runoff coefficient (0.70, assumed) × rain depth × catchment area × 10; peak flow by the Rational Method; water is routed drain to drain, upstream first, at constant intensity. (`simulation-engine/src/hazard_model.py`)

**6. Which data is real?**
Road, drain, facility and substation positions, names and road connectivity, from OpenStreetMap and OpenCity. Capacities, flow direction, power links, thresholds, people and most costs are not. (`docs/data-sources.md`)

**7. What do the five labels mean?**
`REAL_SOURCE_GEOMETRY` from a cited map source; `ESTIMATED_ATTRIBUTE` estimated from a stated basis; `SYNTHETIC_ASSET` invented; `USER_ASSUMPTION` chosen by us; `MODELLED_OUTPUT` calculated by a run. (`README.md`)

**8. Where do the costs come from?**
Drains: a city-wide rate from two news reports (base INR 10.7 crore per km, 3.9 to 11.3) times the mapped reach length, not inflation-adjusted. Substation and nature-based costs have no source and are assumed. (`docs/data-sources.md`)

**9. What if the costs are wrong?**
The optimiser is re-run at the low and high figures. For the 30 mm storm the plan changes at low costs (D2, D3, D4, loss 6) and not at high costs. (`docs/PITCH-NOTES.md`)

**10. Is the optimiser exact or greedy?**
Exact up to 12 candidate upgrades: every affordable combination. Above that, greedy by loss avoided per rupee, which may miss the best plan; the result says which ran. The corridor has 9. (`docs/architecture.md` "Optimiser scaling limit", ADR-013)

**11. Why not integer programming?**
Service loss comes from the cascade and is not a linear function of the chosen upgrades. (`docs/architecture.md`)

**12. What exactly is being minimised?**
Service loss: the priority points of facilities that lose access, power or capacity; then cost. Overflow and blocked roads are reported but not optimised, so some plans raise total overflow. (`docs/end-to-end.md` "Known limitations")

**13. Why can an upgrade increase overflow downstream?**
An upgraded drain is treated as having unlimited capacity, so it passes more water on. That is optimistic and we say so. (`README.md` "Limitations")

**14. How does equity weighting work?**
Each facility's priority weight is multiplied by its assumed people over the average facility's people. In the three demo scenarios the loss figures change and the best plan does not. (ADR-012, `backend/app/simulate.py`)

**15. Where do the people numbers come from?**
They are assumed by service type (hospital 600, school 500, clinic 150). Not census, patient or enrolment data. (`docs/data-sources.md`)

**16. What does the AI do?**
It only picks from five read-only tools that call the same backend as the screens, and explains the result. An answer quoting a number no tool returned is withheld; numbers written as words are not checked. (`backend/app/copilot.py`)

**17. Why is AI only an explainer?**
Engineering numbers have to be reproducible and traceable; a language model is neither. The app works fully without a key. (ADR-002, ADR-008 in `docs/decisions.md`)

**18. Have you run the copilot?**
Only with a mocked model in tests, and the no-key path live. Not against the real service. (`STATUS.md`)

**19. How does failure spread from drains to hospitals?**
Drain overflow blocks linked road points; a facility with no open route is lost; a failed substation cuts power to facilities it serves. Replayed as t0 to t3, which are model stages, not clock time. (`docs/DEMO.md`)

**20. How do you know what one area does to its neighbours?**
The model is run with and without that area's water and failed substations, and only assets outside it that get worse are listed. It follows our assumed drain directions and power links. (`contracts/api.md` 1.9, ADR-017, `backend/app/spread.py`)

**21. How would you add a ward?**
Open any mapped drain from the City map (built by rule, unchecked), or write an ingest, pass the provenance checks and register a dataset. (`docs/architecture.md` "Adding a ward")

**22. How would you add a hazard?**
A deterministic module that returns the same asset states, combined in `scenario.py`, plus a contract change. (`docs/architecture.md` "Adding a hazard")

**23. What real data would replace which assumption?**
Drain survey for capacity, storage and direction; utility records for power links; traffic and full road network for routes; gauges and water-logging logs for the runoff coefficient and road rule; schedule of rates for costs; enrolment and patient numbers for people. (`docs/architecture.md`)

**24. Does it cover all of Bengaluru?**
The City map covers primary and secondary drains as 167 derived catchments, with coarser assumptions than the corridor. Tertiary drains are context only. These results are not findings. (`docs/data-sources.md`)

**25. What is validated and what is not?**
Verified by automated tests: the code behaves as its rules say (mass balance, budget limits, repeatability). Not validated: that the rules describe what happens in Koramangala. (`simulation-engine/tests/`, `docs/validation.md`)
