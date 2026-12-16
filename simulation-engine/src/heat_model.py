"""Deterministic heat-stress model for ambient-temperature hazards.

The model is intentionally free of randomness: identical inputs always produce
byte-identical outputs, exactly like the rainfall model in
:mod:`src.hazard_model`.  It reuses the same three asset states
(``normal``, ``stressed``, ``failed``) so a heat result drops into the existing
cascade without any new vocabulary.

Order of operations ("heat first"):

1. Read the ambient temperature from the hazard, in degrees Celsius.  An asset
   may override it with its own exposure attribute.
2. Classify each heat-sensitive asset against the configured stress and failure
   temperatures.
3. Reduce the available capacity of heat-sensitive assets by the configured
   factor, interpolating linearly between the stress and failure temperatures.
4. Report the reduced capacity so the cascade can propagate the impact to
   whatever depends on that asset (pumps, then public facilities).

Every threshold and factor used here comes from :mod:`src.config` and is marked
USER_ASSUMPTION there: none of the numbers are calibrated, and the model makes
no scientific claim.  The rule is deliberately simple -- a single monotonic
capacity derating driven by one ambient temperature.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from src import config
from src.hazard_model import STATE_FAILED, STATE_NORMAL, STATE_STRESSED

__all__ = [
    "Heat",
    "HeatAssetResult",
    "HeatResult",
    "asset_temperature_c",
    "heat_capacity_factor",
    "heat_state",
    "heat_states_from_graph",
    "is_heat_sensitive",
    "evaluate_heat",
]

# tolerance for treating two floats as equal in classification decisions
_EPS = 1e-9


# ---------------------------------------------------------------------------
# Heat input
# ---------------------------------------------------------------------------


@dataclass
class Heat:
    """An ambient-temperature event.

    ``temperature_c`` alone is enough: it is the ambient air temperature the
    network is exposed to, in degrees Celsius.  It is required, and there is no
    silent default -- an absent temperature is a caller error rather than a
    disguised assumption about the weather.

    The value must be a finite real number.  NaN and both infinities are
    rejected: neither can come from a real thermometer, and both would make the
    classification meaningless -- NaN because every comparison against it is
    false, so it silently reads as "cool" and hides the heat entirely.
    """

    temperature_c: float
    #: optional thresholds for this event; the config assumptions when omitted
    stress_temperature_c: Optional[float] = None
    failure_temperature_c: Optional[float] = None

    def __post_init__(self) -> None:
        if self.stress_temperature_c is not None or self.failure_temperature_c is not None:
            config.validate_heat_config(*self.thresholds())
        if self.temperature_c is None:
            raise ValueError("temperature_c is required")
        if isinstance(self.temperature_c, bool) or not isinstance(self.temperature_c, (int, float)):
            raise TypeError("temperature_c must be a number of degrees Celsius")
        if not math.isfinite(float(self.temperature_c)):
            raise ValueError(
                f"temperature_c must be a finite number of degrees Celsius, got {self.temperature_c!r}"
            )

    def thresholds(self) -> tuple:
        """(stress, failure) temperatures that apply to this event."""
        stress = self.stress_temperature_c
        failure = self.failure_temperature_c
        return (config.HEAT_STRESS_TEMPERATURE_C if stress is None else float(stress),
                config.HEAT_FAILURE_TEMPERATURE_C if failure is None else float(failure))

    def as_dict(self) -> Dict[str, Any]:
        stress, failure = self.thresholds()
        return {
            "temperature_c": float(self.temperature_c),
            "stress_temperature_c": stress,
            "failure_temperature_c": failure,
        }


# ---------------------------------------------------------------------------
# Per-asset derating
# ---------------------------------------------------------------------------


@dataclass
class HeatAssetResult:
    """Deterministic heat result for a single asset."""

    name: str
    temperature_c: float = 0.0
    state: str = STATE_NORMAL
    #: fraction of nominal capacity still available, 1.0 means undamaged
    capacity_factor: float = 1.0
    nominal_capacity: Optional[float] = None
    #: nominal capacity scaled by ``capacity_factor``, when a nominal exists
    available_capacity: Optional[float] = None
    upgrade: Optional[str] = None

    def as_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "temperature_c": self.temperature_c,
            "state": self.state,
            "capacity_factor": self.capacity_factor,
            "nominal_capacity": self.nominal_capacity,
            "available_capacity": self.available_capacity,
            "upgrade": self.upgrade,
        }


@dataclass
class HeatResult:
    """Ambient temperature summary plus the per-asset heat result.

    Derating is reported in two unit-homogeneous fields so a consumer never has
    to guess what a number means:

    * :attr:`derated` holds **capacities**, in the same unit as the asset's own
      nominal capacity (MW for power nodes).  It only ever contains assets whose
      nominal capacity is actually known, so every value in it shares a unit
      with :attr:`assets` ``.nominal_capacity``.
    * :attr:`derated_fraction` holds **dimensionless factors**: ``1 -
      capacity_factor``, the share of capacity lost.  It is keyed for every
      derated asset, including those with no known nominal capacity.
    """

    heat: Dict[str, Any] = field(default_factory=dict)
    assets: Dict[str, HeatAssetResult] = field(default_factory=dict)
    asset_states: Dict[str, str] = field(default_factory=dict)
    #: assets whose available capacity is below their nominal capacity, in the
    #: asset's own capacity unit (never a dimensionless factor)
    derated: Dict[str, float] = field(default_factory=dict)
    #: share of nominal capacity lost per derated asset, dimensionless in [0, 1]
    derated_fraction: Dict[str, float] = field(default_factory=dict)

    def failed_assets(self) -> List[str]:
        return [n for n, s in self.asset_states.items() if s == STATE_FAILED]

    def as_dict(self) -> Dict[str, Any]:
        return {
            "heat": self.heat,
            "assets": {n: a.as_dict() for n, a in self.assets.items()},
            "asset_states": dict(self.asset_states),
            "derated": dict(self.derated),
            "derated_fraction": dict(self.derated_fraction),
        }


# ---------------------------------------------------------------------------
# Unit rules
# ---------------------------------------------------------------------------


def _effective_temperature(temperature_c: float, thresholds: Optional[tuple] = None) -> float:
    """Snap a temperature onto a threshold when it is within ``_EPS`` of one.

    :func:`heat_state` and :func:`heat_capacity_factor` must never disagree
    about the same reading.  Before this helper existed they each applied
    ``_EPS`` in their own way, so a temperature a hair below a threshold could
    be classified ``stressed`` while still carrying full capacity, or classified
    ``stressed`` while already carrying zero.  Both functions now resolve the
    tolerance here, once, and then compare exactly.

    Snapping is deliberate and is what makes the two rules agree: a reading
    within a billionth of a degree of a threshold is that threshold.  A hair
    below the failure temperature therefore counts as *at* it, so the asset is
    reported failed and given the failure capacity together, rather than being
    called stressed while carrying a capacity that no longer matches.
    """
    temperature = float(temperature_c)
    if math.isnan(temperature):
        raise ValueError("temperature_c must not be NaN")
    for threshold in thresholds or (config.HEAT_FAILURE_TEMPERATURE_C, config.HEAT_STRESS_TEMPERATURE_C):
        if abs(temperature - threshold) < _EPS:
            return float(threshold)
    return temperature


def heat_state(temperature_c: float, thresholds: Optional[tuple] = None) -> str:
    """Map an ambient temperature onto one of the three deterministic states.

    At or above the failure temperature the asset has failed; at or above the
    stress temperature it is stressed; otherwise it is normal.  Both bounds are
    inclusive, matching :func:`src.hazard_model.utilised_state`, and a reading
    within :data:`_EPS` of a bound snaps onto it so this function and
    :func:`heat_capacity_factor` always classify the same reading the same way.
    """
    stress_c, failure_c = thresholds or (config.HEAT_STRESS_TEMPERATURE_C, config.HEAT_FAILURE_TEMPERATURE_C)
    temperature = _effective_temperature(temperature_c, (stress_c, failure_c))
    if temperature >= failure_c:
        return STATE_FAILED
    if temperature >= stress_c:
        return STATE_STRESSED
    return STATE_NORMAL


def heat_capacity_factor(temperature_c: float, thresholds: Optional[tuple] = None) -> float:
    """Fraction of nominal capacity available at ``temperature_c``.

    The derating is piecewise linear and monotonic:

    * at or below the stress temperature: ``1.0`` (no loss);
    * between the stress and failure temperatures: falls linearly from ``1.0``
      at the stress temperature to ``HEAT_STRESS_CAPACITY_FACTOR`` at the
      failure temperature;
    * at or above the failure temperature: ``HEAT_FAILURE_CAPACITY_FACTOR``.

    The stress ramp and the failure step are two separate anchors, exactly as
    :mod:`src.config` documents them: the ramp interpolates between the two
    temperatures and lands on the stress factor, and the failure factor takes
    over at the failure temperature.  With the default configuration that is
    ``1.00`` at 35 degC, ``0.80`` at 45 degC, and ``0.00`` at or above it.

    The result is clamped to ``[0.0, 1.0]`` so it can never amplify capacity.
    """
    stress_c, failure_c = thresholds or (config.HEAT_STRESS_TEMPERATURE_C, config.HEAT_FAILURE_TEMPERATURE_C)
    stress_factor = config.HEAT_STRESS_CAPACITY_FACTOR
    failure_factor = config.HEAT_FAILURE_CAPACITY_FACTOR

    temperature = _effective_temperature(temperature_c, (stress_c, failure_c))
    if temperature >= failure_c:
        return _clamp_factor(failure_factor)
    if temperature <= stress_c:
        return 1.0
    if failure_c <= stress_c:  # defensive: a degenerate config collapses to a step
        return _clamp_factor(failure_factor)
    span = failure_c - stress_c
    progress = (temperature - stress_c) / span
    # linear from 1.0 at the stress temperature down to the stress factor,
    # reaching it exactly at the failure temperature
    factor = 1.0 + progress * (stress_factor - 1.0)
    return _clamp_factor(factor)


def _clamp_factor(factor: float) -> float:
    return max(0.0, min(1.0, float(factor)))


# ---------------------------------------------------------------------------
# Graph-facing helpers
# ---------------------------------------------------------------------------


_TRUE_STRINGS = frozenset({"true", "1", "yes", "on"})
_FALSE_STRINGS = frozenset({"false", "0", "no", "off", ""})


def _flag_is_true(value: Any, attribute: str) -> bool:
    """Read a boolean node attribute, rejecting ambiguous spellings.

    Only the boolean ``True`` enables a flag, so a heat-sensitive marker is
    never switched on by an accident of Python truthiness (the string
    ``"false"``, ``[0]`` or ``float("nan")`` are all truthy).  The common JSON
    round-trip spellings of a boolean are accepted as themselves; anything else
    is a caller error rather than a guess.
    """
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        folded = value.strip().lower()
        if folded in _TRUE_STRINGS:
            return True
        if folded in _FALSE_STRINGS:
            return False
        raise TypeError(
            f"{attribute} must be a boolean (true/false), got the string {value!r}"
        )
    if isinstance(value, int) and not isinstance(value, bool):
        if value in (0, 1):
            return bool(value)
        raise TypeError(f"{attribute} must be a boolean (true/false), got {value!r}")
    raise TypeError(f"{attribute} must be a boolean (true/false), got {type(value).__name__}")


def _finite_float(value: Any, attribute: str) -> float:
    """Coerce a node attribute to a finite float, or raise a typed error."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{attribute} must be a number, got {type(value).__name__}")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{attribute} must be finite, got {value!r}")
    return number


def is_heat_sensitive(data: Dict[str, Any]) -> bool:
    """True when a node opts into the heat rule.

    Only a node explicitly marked ``True`` is classified, so unrelated asset
    types are never affected by the heat hazard and a serialised ``"false"``
    is not mistaken for an opt-in.
    """
    try:
        return _flag_is_true(data.get(config.HEAT_SENSITIVE_ATTRIBUTE), config.HEAT_SENSITIVE_ATTRIBUTE)
    except TypeError:
        # An unreadable marker on an unrelated node is not heat-sensitive.
        return False


def asset_temperature_c(data: Dict[str, Any], ambient_c: float) -> float:
    """Temperature an asset sees: its own exposure, else the ambient value.

    The ambient fallback is validated by :class:`Heat`; an asset's own
    ``HEAT_EXPOSURE_ATTRIBUTE`` is validated here, so a non-numeric or
    non-finite exposure is a caller error instead of a silent "cool" asset.
    Only heat-sensitive assets are ever asked for their exposure, so a stray
    exposure attribute on an unrelated node is ignored.
    """
    exposure = data.get(config.HEAT_EXPOSURE_ATTRIBUTE)
    if exposure is None:
        return float(ambient_c)
    return _finite_float(exposure, config.HEAT_EXPOSURE_ATTRIBUTE)


def heat_states_from_graph(graph: Any, ambient_c: float) -> Dict[str, str]:
    """Heat state per heat-sensitive node, keyed by node name."""
    states: Dict[str, str] = {}
    if graph is None:
        return states
    for node, data in sorted(graph.nodes(data=True), key=lambda item: str(item[0])):
        if not is_heat_sensitive(data):
            continue
        states[str(node)] = heat_state(asset_temperature_c(data, ambient_c))
    return states


def _nominal_capacity(data: Dict[str, Any]) -> Optional[float]:
    """Nominal capacity of a node, in whatever unit the network uses.

    Returns ``None`` only when the node genuinely declares **no** capacity
    attribute -- that is a legitimate "this asset has no capacity to derate"
    case, not an error.  A capacity attribute that *is* present but malformed
    (non-numeric, non-finite, or negative) raises instead of quietly degrading
    to ``None``.  The previous silent fallback turned a typo such as
    ``capacity_mw="8,0"`` into "no capacity", and let ``NaN`` propagate into
    ``available_capacity`` and on into the cascade.
    """
    for key in ("capacity_mw", "capacity", "capacity_m3s"):
        value = data.get(key)
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(
                f"node attribute {key!r} must be a number, got {type(value).__name__}"
            )
        capacity = float(value)
        if not math.isfinite(capacity):
            raise ValueError(f"node attribute {key!r} must be finite, got {value!r}")
        if capacity < 0.0:
            raise ValueError(f"node attribute {key!r} must not be negative, got {value!r}")
        return capacity
    return None


def _is_upgraded(data: Dict[str, Any], upgrades: Any) -> bool:
    upgrade_set = set(upgrades or ())
    name = data.get(config.UPGRADE_ATTRIBUTE)
    return bool(name) and name in upgrade_set


def _is_graph_like(graph: Any) -> bool:
    """True when ``graph`` offers the read-only networkx surface this module uses."""
    return all(callable(getattr(graph, name, None)) for name in ("nodes", "edges", "has_node"))


def evaluate_heat(graph: Any, heat: Heat, upgrades: Any = ()) -> HeatResult:
    """Classify and derate every heat-sensitive asset on ``graph``.

    Read-only: neither the graph nor the hazard is modified.  An asset whose
    upgrade is in ``upgrades`` is reported ``normal`` with full capacity, so a
    heat-hardening upgrade is a no-op derating rather than a special case
    elsewhere in the engine.

    ``graph`` is either a networkx graph or ``None`` (an empty result).  A
    non-graph object is rejected rather than reported as an empty network, so a
    wiring mistake cannot masquerade as "no heat-sensitive assets".
    """
    if not isinstance(heat, Heat):
        raise TypeError("heat must be a heat_model.Heat")
    if graph is not None and not _is_graph_like(graph):
        raise TypeError("graph must be a networkx.Graph or None")

    result = HeatResult(heat=heat.as_dict())
    if graph is None:
        return result

    ambient = float(heat.temperature_c)
    for node, data in sorted(graph.nodes(data=True), key=lambda item: str(item[0])):
        if not is_heat_sensitive(data):
            continue
        name = str(node)
        nominal = _nominal_capacity(data)
        if _is_upgraded(data, upgrades):
            result.assets[name] = HeatAssetResult(
                name=name,
                temperature_c=asset_temperature_c(data, ambient),
                state=STATE_NORMAL,
                capacity_factor=1.0,
                nominal_capacity=nominal,
                available_capacity=nominal,
                upgrade=data.get(config.UPGRADE_ATTRIBUTE),
            )
            result.asset_states[name] = STATE_NORMAL
            continue

        temperature = asset_temperature_c(data, ambient)
        factor = heat_capacity_factor(temperature, heat.thresholds())
        available = None if nominal is None else nominal * factor
        state = heat_state(temperature, heat.thresholds())

        result.assets[name] = HeatAssetResult(
            name=name,
            temperature_c=temperature,
            state=state,
            capacity_factor=factor,
            nominal_capacity=nominal,
            available_capacity=available,
            upgrade=data.get(config.UPGRADE_ATTRIBUTE),
        )
        result.asset_states[name] = state
        if factor < 1.0 - _EPS:
            # two unit-homogeneous views: an actual capacity when the nominal is
            # known, and always the dimensionless share of capacity lost
            if available is not None:
                result.derated[name] = available
            result.derated_fraction[name] = 1.0 - factor
    return result
