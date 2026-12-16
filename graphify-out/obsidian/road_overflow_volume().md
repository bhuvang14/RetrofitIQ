---
source_file: "simulation-engine/src/hazard_model.py"
type: "code"
community: "Hazard Model Core"
location: "L449"
tags:
  - graphify/code
  - graphify/EXTRACTED
  - community/Hazard_Model_Core
---

# road_overflow_volume()

## Connections
- [[HazardResult]] - `references` [EXTRACTED]
- [[Network]] - `references` [EXTRACTED]
- [[Overflow volume of the drain linked to a road, in m3. A road is fed by exactly…]] - `rationale_for` [EXTRACTED]
- [[blocked_roads()]] - `calls` [EXTRACTED]
- [[hazard_model.py]] - `contains` [EXTRACTED]
- [[test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic()]] - `calls` [EXTRACTED]
- [[test_road_blocking_uses_the_config_overflow_threshold()]] - `calls` [EXTRACTED]

#graphify/code #graphify/EXTRACTED #community/Hazard_Model_Core