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

from typing import Dict, Optional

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

# assumed: overflow volume, in m3, that a drain may spill onto a linked road
# before that road is impassable.  A road is blocked when the overflow of the
# drain it is linked to reaches this volume.
ROAD_OVERFLOW_THRESHOLD_M3 = 30.0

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
# Heat hazard (ambient temperature)
# ---------------------------------------------------------------------------

# Every constant in this block is a USER_ASSUMPTION: a placeholder chosen for
# the demo network.  None of them are calibrated against measured equipment
# data, standards or field observations, and none should be read as a
# scientific or engineering recommendation.
#
# Units: temperature -> degrees Celsius (degC), capacity -> the asset's own
# unit (MW for power nodes), ratios -> dimensionless.

# USER_ASSUMPTION: ambient temperature at or above which heat-sensitive
# infrastructure is "stressed" but still operating.
HEAT_STRESS_TEMPERATURE_C = 35.0

# USER_ASSUMPTION: ambient temperature at or above which heat-sensitive
# infrastructure fails outright.
HEAT_FAILURE_TEMPERATURE_C = 45.0

# USER_ASSUMPTION: fraction of nominal capacity still available at the stress
# temperature.  Capacity falls linearly from 1.0 at or below the stress
# temperature to this value at the failure temperature, then to
# HEAT_FAILURE_CAPACITY_FACTOR at and above it.
HEAT_STRESS_CAPACITY_FACTOR = 0.80

# USER_ASSUMPTION: fraction of nominal capacity still available at or above the
# failure temperature.
HEAT_FAILURE_CAPACITY_FACTOR = 0.00

# USER_ASSUMPTION: node attribute marking an asset as heat-sensitive.  Only
# nodes carrying this attribute as True are classified by the heat rule, so
# unrelated asset types are never touched.
HEAT_SENSITIVE_ATTRIBUTE = "heat_sensitive"

# USER_ASSUMPTION: node / edge attribute naming the ambient temperature an
# asset is exposed to, overriding the hazard's ambient temperature for that
# asset alone (e.g. a shaded or exposed installation).
HEAT_EXPOSURE_ATTRIBUTE = "heat_exposure_c"


def validate_heat_config(
    stress_c: Optional[float] = None,
    failure_c: Optional[float] = None,
    stress_factor: Optional[float] = None,
    failure_factor: Optional[float] = None,
) -> None:
    """Check the heat constants are internally consistent, else raise.

    The heat rule assumes a capacity schedule that never *increases* with
    temperature.  Two invariants make that true, and neither is enforced by the
    constants themselves, so a mis-typed placeholder would silently invert the
    physics instead of failing loudly:

    * ``stress_c < failure_c`` -- a stress threshold above the failure
      threshold would make the ramp run backwards and the failure step land
      below the stress band;
    * ``failure_factor <= stress_factor`` -- an inverted pair makes capacity
      *rise* again at the failure temperature, so a hotter day would report
      more available capacity than a cooler one.

    Both factors are additionally required to lie in ``[0, 1]`` so the derating
    can never amplify capacity before the runtime clamp applies.

    Every argument defaults to ``None`` and is resolved against the module
    constants *at call time*, so this function always inspects the values
    currently configured rather than a snapshot taken when it was defined.

    Raises ``ValueError`` on the first violated invariant.  Never called at
    import time: the module stays importable so a caller can inspect and report
    a bad configuration rather than being unable to import the package at all.
    """
    if stress_c is None:
        stress_c = HEAT_STRESS_TEMPERATURE_C
    if failure_c is None:
        failure_c = HEAT_FAILURE_TEMPERATURE_C
    if stress_factor is None:
        stress_factor = HEAT_STRESS_CAPACITY_FACTOR
    if failure_factor is None:
        failure_factor = HEAT_FAILURE_CAPACITY_FACTOR

    if not (stress_c < failure_c):
        raise ValueError(
            "HEAT_STRESS_TEMPERATURE_C must be strictly below "
            f"HEAT_FAILURE_TEMPERATURE_C (got {stress_c!r} and {failure_c!r})"
        )
    if not (failure_factor <= stress_factor):
        raise ValueError(
            "HEAT_FAILURE_CAPACITY_FACTOR must not exceed "
            "HEAT_STRESS_CAPACITY_FACTOR, otherwise capacity rises with "
            f"temperature (got {failure_factor!r} and {stress_factor!r})"
        )
    for label, factor in (
        ("HEAT_STRESS_CAPACITY_FACTOR", stress_factor),
        ("HEAT_FAILURE_CAPACITY_FACTOR", failure_factor),
    ):
        if not (0.0 <= factor <= 1.0):
            raise ValueError(f"{label} must lie in [0.0, 1.0], got {factor!r}")


def assert_heat_config() -> None:
    """Validate the heat constants **as they are currently configured**.

    Separate from :func:`validate_heat_config` so tests can probe arbitrary
    constants without touching the live module state.
    """
    validate_heat_config()


assert_heat_config()

# ---------------------------------------------------------------------------
# Cascade scoring
# ---------------------------------------------------------------------------

# assumed: cascade score of an asset is the service loss observed when that
# asset alone is failed (prompt definition).  No extra weighting factor is
# applied; the value is reported in service-loss units.
