"""Central thresholds for the deterministic hazard + cascade model.

Every number that acts as a threshold, capacity or classification boundary lives
here as a named module-level constant so it can be edited in one place.  Each one
is marked ``assumed`` because none of them are calibrated against measured data
yet; they are engineering placeholders for the demo network.

Units used throughout the simulation:
    flow      -> m3/s
    volume    -> m3
    rainfall  -> mm/h (intensity) and mm (depth)
    area      -> ha
    priority  -> dimensionless weight, larger means more important
"""

from __future__ import annotations

from typing import Dict

# ---------------------------------------------------------------------------
# Hydrology
# ---------------------------------------------------------------------------

# assumed: rational-method unit conversion for i in mm/h and A in ha.
# (1 mm/h over 1 ha is 0.002778 m3/s; 0.00278 is the rounded convention.)
RATIONAL_COEFFICIENT = 0.00278

# assumed: default runoff coefficient (C) for a medium-density mixed catchment.
DEFAULT_RUNOFF_COEFFICIENT = 0.70

# assumed: 1 mm of rain over 1 ha is 10 m3 of water.
RAIN_DEPTH_TO_VOLUME_FACTOR = 10.0

# assumed: default storm duration used to turn a rainfall depth into a
# constant-intensity event when the hazard only supplies a depth.
DEFAULT_STORM_DURATION_HOURS = 1.0

# ---------------------------------------------------------------------------
# Drainage network capacities (per drain node)
# ---------------------------------------------------------------------------

# assumed: a drain node at or above this utilisation is "stressed" but still
# passing everything it receives.
DRAIN_STRESS_UTILISATION = 0.80

# assumed: a drain node receiving more than this multiple of its capacity
# fails outright (pipe collapse / blockage) instead of only overflowing.
DRAIN_FAILURE_UTILISATION = 2.00

# assumed: fallback conveyance capacity for a drain node with no explicit
# capacity_m3s attribute.
DEFAULT_DRAIN_CAPACITY_M3S = 1.00

# assumed: fallback inline storage for a drain node with no explicit
# storage_m3 attribute.
DEFAULT_DRAIN_STORAGE_M3 = 500.0

# ---------------------------------------------------------------------------
# Asset health classification
# ---------------------------------------------------------------------------

# assumed: a component whose utilisation (load / capacity) reaches this ratio
# becomes "stressed".
ASSET_STRESS_UTILISATION = 0.80

# assumed: a component whose utilisation reaches this ratio becomes "failed".
ASSET_FAILURE_UTILISATION = 1.00

# assumed: depth of standing water on a road, in metres, above which the road
# is impassable.  Comes from the linked drain node's overflow volume spread
# over the road's surface area.
ROAD_FLOOD_DEPTH_THRESHOLD_M = 0.30

# assumed: road surface area in m2 used when a road carries no explicit
# area_m2 attribute and no positive length_m attribute.
DEFAULT_ROAD_AREA_M2 = 2000.0

# assumed: effective width in metres used to turn a road's length_m into a
# surface area when area_m2 is absent.
DEFAULT_ROAD_WIDTH_M = 8.0

# ---------------------------------------------------------------------------
# Facilities and service loss
# ---------------------------------------------------------------------------

# assumed: a critical service at or above this utilisation is "over capacity"
# and therefore counts as lost even if it is powered and reachable.
FACILITY_OVER_CAPACITY_UTILISATION = 1.00

# assumed: default priority weight per critical-service type.  Anything that
# is not listed falls back to DEFAULT_PRIORITY_WEIGHT.
DEFAULT_PRIORITY_WEIGHTS: Dict[str, float] = {
    "hospital": 10.0,
    "clinic": 8.0,
    "school": 6.0,
    "shelter": 5.0,
    "water_station": 4.0,
}

# assumed: priority weight for a facility with no service_type attribute and
# no explicit priority_weight attribute.
DEFAULT_PRIORITY_WEIGHT = 1.0

# ---------------------------------------------------------------------------
# Graph conventions
# ---------------------------------------------------------------------------

# assumed: node attribute holding the layer name ("drainage", "road", "power",
# "critical_service").
LAYER_ATTRIBUTE = "layer"

LAYER_DRAINAGE = "drainage"
LAYER_ROAD = "road"
LAYER_POWER = "power"
LAYER_CRITICAL_SERVICE = "critical_service"

# assumed: edge attribute pointing a road or facility at the drain node whose
# overflow floods it.
DRAIN_LINK_ATTRIBUTE = "drain"

# assumed: edge attribute pointing a pump or clinic at the power node it
# depends on.
POWER_LINK_ATTRIBUTE = "power"

# assumed: edge attribute marking a road as the network entry point that the
# reachability walk starts from.
ENTRY_ATTRIBUTE = "entry"

# assumed: fallback entry node name when no road edge carries entry=True.
DEFAULT_ENTRY_NODE = "entry"

# assumed: node / edge attribute naming an upgrade that repairs or protects
# the element when the name is present in the ``upgrades`` set.
UPGRADE_ATTRIBUTE = "upgrade"

# assumed: pumps are drainage layer nodes tagged with this node_type; they
# stop passing flow once the power node they link to has failed.
NODE_TYPE_ATTRIBUTE = "node_type"
PUMP_NODE_TYPE = "pump"

# assumed: capacity multiplier applied to a drain node carrying a pump that is
# still powered.
PUMPED_DRAIN_CAPACITY_FACTOR = 1.50

# ---------------------------------------------------------------------------
# Cascade scoring
# ---------------------------------------------------------------------------

# assumed: cascade score of an asset is the service loss observed when that
# asset alone is failed (prompt definition).  No extra weighting factor is
# applied; the value is reported in service-loss units.
