---
source_file: "simulation-engine/src/heat_model.py"
type: "code"
community: "Heat Derating & Tests"
location: "L207"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Heat_Derating__Tests
---

# heat_capacity_factor()

## Connections
- [[Fraction of nominal capacity available at ``temperature_c``. The derating is…]] - `rationale_for` [EXTRACTED]
- [[_clamp_factor()]] - `calls` [EXTRACTED]
- [[_effective_temperature()]] - `calls` [EXTRACTED]
- [[evaluate_heat()_1]] - `calls` [EXTRACTED]
- [[heat_model.py]] - `contains` [EXTRACTED]
- [[test_capacity_factor_is_monotonic_and_hits_the_configured_bounds()]] - `calls` [EXTRACTED]
- [[test_capacity_factor_never_increases_with_temperature()]] - `calls` [EXTRACTED]
- [[test_capacity_is_reduced_by_the_derating_factor()]] - `calls` [EXTRACTED]
- [[test_crossing_the_stress_threshold_marks_the_asset_stressed()]] - `calls` [EXTRACTED]
- [[test_extreme_temperatures_do_not_exceed_the_capacity_bounds()]] - `calls` [EXTRACTED]
- [[test_failure_boundary_sits_exactly_where_the_load_is_reached()]] - `calls` [EXTRACTED]
- [[test_heat.py]] - `imports` [EXTRACTED]
- [[test_state_and_capacity_factor_never_contradict_each_other()]] - `calls` [EXTRACTED]
- [[test_stress_capacity_factor_actually_drives_the_ramp()]] - `calls` [EXTRACTED]
- [[test_stress_ramp_is_anchored_on_the_stress_factor_not_the_failure_factor()]] - `calls` [EXTRACTED]
- [[test_the_eps_band_below_the_failure_temperature_is_consistent()]] - `calls` [EXTRACTED]
- [[test_the_eps_band_below_the_stress_temperature_is_consistent()]] - `calls` [EXTRACTED]
- [[test_very_large_but_finite_temperatures_are_still_accepted()]] - `calls` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Heat_Derating__Tests