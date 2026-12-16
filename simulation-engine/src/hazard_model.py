"""Deterministic rainfall-runoff and drainage-routing model.

The model is intentionally free of randomness: identical inputs always produce
byte-identical outputs, and no asset carries a probability.  Every asset ends up
in exactly one of three states -- ``normal``, ``stressed`` or ``failed``.

Order of operations ("rain first"):

1. Peak flow  ``Q = 0.00278 * C * i * A``   (i in mm/h, A in ha) -> m3/s
2. Runoff volume ``V = C * rain_depth_mm * A * 10``             -> m3
3. Route that volume down the drainage chain in upstream-to-downstream order
   at constant intensity.  Each drain passes up to its capacity, stores up to
   its storage limit, and reports the remainder as overflow.  Whatever a drain
   passes becomes the inflow of the next drain downstream.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence

from src import config

# ---------------------------------------------------------------------------
# Asset states (deterministic, mutually exclusive)
# ---------------------------------------------------------------------------

STATE_NORMAL = "normal"
STATE_STRESSED = "stressed"
STATE_FAILED = "failed"

ASSET_STATES = (STATE_NORMAL, STATE_STRESSED, STATE_FAILED)

# tolerance for treating two floats as equal in classification decisions
_EPS = 1e-9


# ---------------------------------------------------------------------------
# Hazard input
# ---------------------------------------------------------------------------


@dataclass
class Hazard:
    """A rainfall event plus the catchment it falls on.

    ``rain_depth_mm`` alone is enough: when ``duration_hours`` is not given the
    constant-intensity event is assumed to last
    ``config.DEFAULT_STORM_DURATION_HOURS``, so ``intensity_mm_h`` is derived
    from the depth.  Supplying ``intensity_mm_h`` explicitly overrides that.
    """

    rain_depth_mm: float
    duration_hours: float = config.DEFAULT_STORM_DURATION_HOURS
    runoff_coefficient: float = config.DEFAULT_RUNOFF_COEFFICIENT
    catchment_area_ha: float = 0.0
    intensity_mm_h: Optional[float] = None
    #: explicit peak flow override, m3/s; when set it wins over the formula
    peak_flow_m3s: Optional[float] = None

    def resolved_intensity(self) -> float:
        """Constant rainfall intensity in mm/h."""
        if self.intensity_mm_h is not None:
            return float(self.intensity_mm_h)
        if self.duration_hours <= 0:
            raise ValueError("duration_hours must be positive")
        return float(self.rain_depth_mm) / float(self.duration_hours)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "rain_depth_mm": self.rain_depth_mm,
            "duration_hours": self.duration_hours,
            "runoff_coefficient": self.runoff_coefficient,
            "catchment_area_ha": self.catchment_area_ha,
            "intensity_mm_h": self.resolved_intensity(),
            "peak_flow_m3s": self.peak_flow(),
        }

    def peak_flow(self) -> float:
        """Peak flow Q in m3/s for the whole catchment."""
        if self.peak_flow_m3s is not None:
            return float(self.peak_flow_m3s) * self.runoff_coefficient
        return peak_flow_m3s(
            runoff_coefficient=self.runoff_coefficient,
            intensity_mm_h=self.resolved_intensity(),
            area_ha=self.catchment_area_ha,
        )

    def runoff_volume(self) -> float:
        """Runoff volume V in m3 for the whole catchment."""
        return runoff_volume_m3(
            runoff_coefficient=self.runoff_coefficient,
            rain_depth_mm=self.rain_depth_mm,
            area_ha=self.catchment_area_ha,
        )


# ---------------------------------------------------------------------------
# Unit formulas
# ---------------------------------------------------------------------------


def peak_flow_m3s(runoff_coefficient: float, intensity_mm_h: float, area_ha: float) -> float:
    """Peak flow in m3/s: ``0.00278 * C * i * A`` with i in mm/h and A in ha."""
    return (
        config.RATIONAL_COEFFICIENT
        * float(runoff_coefficient)
        * float(intensity_mm_h)
        * float(area_ha)
    )


def runoff_volume_m3(runoff_coefficient: float, rain_depth_mm: float, area_ha: float) -> float:
    """Runoff volume in m3: ``C * rain_depth_mm * A * 10``."""
    return (
        float(runoff_coefficient)
        * float(rain_depth_mm)
        * float(area_ha)
        * config.RAIN_DEPTH_TO_VOLUME_FACTOR
    )


def utilised_state(utilisation: float) -> str:
    """Map a load/capacity ratio onto one of the three deterministic states."""
    if utilisation >= config.ASSET_FAILURE_UTILISATION - _EPS:
        return STATE_FAILED
    if utilisation >= config.ASSET_STRESS_UTILISATION - _EPS:
        return STATE_STRESSED
    return STATE_NORMAL


# ---------------------------------------------------------------------------
# Drain catalogue
# ---------------------------------------------------------------------------


@dataclass
class Drain:
    """One drainage node in the routing chain."""

    name: str
    capacity_m3s: float = config.DEFAULT_DRAIN_CAPACITY_M3S
    storage_m3: float = config.DEFAULT_DRAIN_STORAGE_M3
    #: catchment area whose runoff lands on this drain, in ha
    area_ha: float = 0.0
    #: upstream drain name, or None for the head of the chain
    upstream: Optional[str] = None
    #: downstream drain name, or None when the drain discharges out of system
    downstream: Optional[str] = None
    #: name of the power node feeding a pump at this drain, if any
    power_dependency: Optional[str] = None
    #: upgrade name that protects this drain, if any
    upgrade: Optional[str] = None
    #: node_type tag from the graph, e.g. "pump"
    node_type: Optional[str] = None


@dataclass
class DrainResult:
    """Deterministic routing result for a single drain node."""

    name: str
    inflow_m3: float = 0.0
    passed_m3: float = 0.0
    stored_m3: float = 0.0
    overflow_m3: float = 0.0
    capacity_m3s: float = 0.0
    inflow_rate_m3s: float = 0.0
    utilisation: float = 0.0
    state: str = STATE_NORMAL
    pumped: bool = True
    upgrade: Optional[str] = None

    @property
    def mass_balance_residual(self) -> float:
        """``inflow - (passed + stored + overflow)``; zero when balanced."""
        return self.inflow_m3 - (self.passed_m3 + self.stored_m3 + self.overflow_m3)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "inflow_m3": self.inflow_m3,
            "passed_m3": self.passed_m3,
            "stored_m3": self.stored_m3,
            "overflow_m3": self.overflow_m3,
            "capacity_m3s": self.capacity_m3s,
            "inflow_rate_m3s": self.inflow_rate_m3s,
            "utilisation": self.utilisation,
            "state": self.state,
            "pumped": self.pumped,
            "upgrade": self.upgrade,
            "mass_balance_residual": self.mass_balance_residual,
        }


# ---------------------------------------------------------------------------
# Network model
# ---------------------------------------------------------------------------


@dataclass
class Network:
    """Hand-built layers plus the static catalogue needed for routing."""

    #: networkx graph with drainage / road / power / critical_service layers
    graph: Any = None
    drains: Dict[str, Drain] = field(default_factory=dict)
    #: road node/edge id -> drain name whose overflow floods it
    road_drain_links: Dict[str, str] = field(default_factory=dict)
    #: power node name -> set of pump drain names it feeds
    pump_power_links: Dict[str, List[str]] = field(default_factory=dict)
    #: road edge/segment id -> length in metres
    road_lengths_m: Dict[str, float] = field(default_factory=dict)
    #: road edge/segment id -> surface area in m2
    road_areas_m2: Dict[str, float] = field(default_factory=dict)
    #: roads whose flooding also depends on what the next drain downstream spilt
    road_tertiary_drains: Dict[str, List[str]] = field(default_factory=dict)
    #: facility name -> road node it is reached from
    facility_access: Dict[str, str] = field(default_factory=dict)
    #: facility name -> drain name its site drains to
    facility_drains: Dict[str, str] = field(default_factory=dict)
    #: entry node for road reachability
    entry_node: Optional[str] = None
    #: drain name -> upgrade name
    drain_upgrades: Dict[str, str] = field(default_factory=dict)
    #: infrastructure name -> upgrade name
    infrastructure_upgrades: Dict[str, str] = field(default_factory=dict)


@dataclass
class HazardResult:
    """Rainfall summary plus the routed drainage result."""

    hazard: Dict[str, Any] = field(default_factory=dict)
    total_peak_flow_m3s: float = 0.0
    total_runoff_volume_m3: float = 0.0
    routed_volume_m3: float = 0.0
    total_inflow_m3: float = 0.0
    total_passed_m3: float = 0.0
    total_stored_m3: float = 0.0
    total_overflow_m3: float = 0.0
    mass_balance_residual_m3: float = 0.0
    draining_out_of_system_m3: float = 0.0
    drain_order: List[str] = field(default_factory=list)
    drains: Dict[str, DrainResult] = field(default_factory=dict)
    asset_states: Dict[str, str] = field(default_factory=dict)
    timed_out_drains: List[str] = field(default_factory=list)

    def overflow_by_drain(self) -> Dict[str, float]:
        return {name: d.overflow_m3 for name, d in self.drains.items() if d.overflow_m3 > 0.0}

    def failed_drains(self) -> List[str]:
        return [n for n, s in self.asset_states.items() if s == STATE_FAILED]

    def as_dict(self) -> Dict[str, Any]:
        return {
            "hazard": self.hazard,
            "total_peak_flow_m3s": self.total_peak_flow_m3s,
            "total_runoff_volume_m3": self.total_runoff_volume_m3,
            "routed_volume_m3": self.routed_volume_m3,
            "total_inflow_m3": self.total_inflow_m3,
            "total_passed_m3": self.total_passed_m3,
            "total_stored_m3": self.total_stored_m3,
            "total_overflow_m3": self.total_overflow_m3,
            "mass_balance_residual_m3": self.mass_balance_residual_m3,
            "draining_out_of_system_m3": self.draining_out_of_system_m3,
            "drain_order": list(self.drain_order),
            "drains": {n: d.as_dict() for n, d in self.drains.items()},
            "asset_states": dict(self.asset_states),
            "timed_out_drains": list(self.timed_out_drains),
        }


# ---------------------------------------------------------------------------
# Routing helpers
# ---------------------------------------------------------------------------


def _effective_capacity(drain: Drain, pumped: bool, protect: bool) -> float:
    """Conveyance capacity of a drain once pumping and upgrades are applied."""
    capacity = float(drain.capacity_m3s)
    if drain.node_type == config.PUMP_NODE_TYPE and pumped:
        capacity *= config.PUMPED_DRAIN_CAPACITY_FACTOR
    if protect:
        # assumed: an upgrade clears the pipe, so the node never fails.
        capacity = float("inf")
    return capacity


def _is_protected(network: Network, drain: Drain, upgrades: Sequence[str]) -> bool:
    upgrade_set = upgrades if isinstance(upgrades, (set, frozenset)) else set(upgrades)
    upgrade_name = network.drain_upgrades.get(drain.name, drain.upgrade)
    return bool(upgrade_name) and upgrade_name in upgrade_set


def topological_drain_order(network: Network) -> List[str]:
    """Upstream-to-downstream order of the drainage chain.

    Deterministic: falls back to lexicographic order when the ``upstream``
    pointers form a cycle or reference unknown drains.
    """
    drains = network.drains
    ordered: List[str] = []
    visited: set = set()

    for start in sorted(drains):
        if start in visited:
            continue
        chain: List[str] = []
        current: Optional[str] = start
        while current is not None and current in drains and current not in visited:
            visited.add(current)
            chain.append(current)
            current = drains[current].upstream
        ordered.extend(reversed(chain))

    ordered = [name for name in ordered if name in drains]
    if len(ordered) != len(drains):
        missing = sorted(set(drains) - set(ordered))
        raise ValueError(f"drain order could not be resolved for: {missing}")
    return ordered


def route_drainage(
    network: Network,
    hazard: Hazard,
    failed_drains: Optional[Sequence[str]] = None,
    failed_power: Optional[Sequence[str]] = None,
    protected_drains: Optional[Sequence[str]] = None,
    area_overrides: Optional[Dict[str, float]] = None,
) -> HazardResult:
    """Route the storm through the drainage chain, upstream to downstream.

    Args:
        network: the layered network and its drain catalogue.
        hazard: the rainfall event.
        failed_drains: drains toggled to ``failed`` for sensitivity runs.
        failed_power: power nodes toggled to ``failed``; a pump drain linked to
            one of them stops passing flow and only stores.
        protected_drains: drains treated as upgraded (unbounded capacity).
        area_overrides: per-drain catchment area in ha, replacing the areas in
            the catalogue (used for single-asset sensitivity runs).

    Each drain receives its own runoff plus whatever the drain directly upstream
    passed, passes flow up to ``capacity_m3s * duration_hours * 3600``, stores
    up to ``storage_m3``, and reports the remainder as overflow.
    """
    failed_drain_set = set(failed_drains or ())
    failed_power_set = set(failed_power or ())
    protected_set = set(protected_drains or ())
    overrides = dict(area_overrides or {})

    intensity = hazard.resolved_intensity()
    duration_s = float(hazard.duration_hours) * 3600.0

    result = HazardResult(hazard=hazard.as_dict())
    result.timed_out_drains = sorted(failed_drain_set & set(network.drains))

    order = topological_drain_order(network)
    result.drain_order = order

    passed_into: Dict[str, float] = {name: 0.0 for name in order}

    for name in order:
        drain = network.drains[name]
        area_ha = overrides[name] if name in overrides else drain.area_ha
        own_runoff = runoff_volume_m3(hazard.runoff_coefficient, hazard.rain_depth_mm, area_ha)
        own_peak = peak_flow_m3s(hazard.runoff_coefficient, intensity, area_ha)

        # a pump drain dies when its power node has failed
        pumped = not (drain.power_dependency and drain.power_dependency in failed_power_set)
        protect = name in protected_set or _is_protected(network, drain, protected_set)
        explicitly_failed = name in failed_drain_set

        capacity_m3s = _effective_capacity(drain, pumped, protect)
        if explicitly_failed or not pumped and drain.node_type == config.PUMP_NODE_TYPE:
            capacity_m3s = 0.0

        inflow = own_runoff + passed_into.get(name, 0.0)
        capacity_m3 = capacity_m3s * duration_s if capacity_m3s != float("inf") else float("inf")
        passed = min(inflow, capacity_m3)
        remaining = inflow - passed
        stored = min(remaining, float(drain.storage_m3))
        overflow = remaining - stored

        # a collapsed drain stores nothing and passes nothing
        if explicitly_failed:
            passed, stored, overflow = 0.0, 0.0, inflow

        # utilisation is judged on the drain's own catchment, not on what
        # arrives from upstream: an oversized chain below an undersized head
        # drain is not itself overloaded.
        utilisation = 0.0 if capacity_m3s == float("inf") else (
            own_peak / capacity_m3s if capacity_m3s > 0 else float("inf")
        )
        if capacity_m3s == float("inf"):
            state = STATE_NORMAL
        elif explicitly_failed:
            state = STATE_FAILED
        else:
            state = utilised_state(utilisation)
            if drain.node_type == config.PUMP_NODE_TYPE and not pumped:
                state = STATE_FAILED

        drain_result = DrainResult(
            name=name,
            inflow_m3=inflow,
            passed_m3=passed,
            stored_m3=stored,
            overflow_m3=overflow,
            capacity_m3s=capacity_m3s,
            inflow_rate_m3s=inflow / duration_s if duration_s > 0 else 0.0,
            utilisation=utilisation,
            state=state,
            pumped=pumped,
            upgrade=network.drain_upgrades.get(name),
        )
        result.drains[name] = drain_result
        result.asset_states[name] = state

        downstream = drain.downstream
        if downstream is None:
            result.draining_out_of_system_m3 += passed
        elif downstream in passed_into:
            passed_into[downstream] += passed
        else:
            result.draining_out_of_system_m3 += passed

        result.total_inflow_m3 += inflow
        result.total_passed_m3 += passed
        result.total_stored_m3 += stored
        result.total_overflow_m3 += overflow
        result.total_runoff_volume_m3 += own_runoff
        result.total_peak_flow_m3s += own_peak

    # routed volume = water the drains actually saw (own runoff + upstream pass)
    result.routed_volume_m3 = result.total_inflow_m3
    # inflow = passed + stored + overflow holds per drain, so it holds in total
    result.mass_balance_residual_m3 = result.total_inflow_m3 - (
        result.total_passed_m3 + result.total_stored_m3 + result.total_overflow_m3
    )
    return result


def spill_volume_on_road(network: Network, hazard_result: HazardResult, road: str) -> float:
    """Volume of drain overflow landing on a road, in m3.

    The road is fed by the drain it is linked to and, when the catalogue names
    further drains (``road_tertiary_drains``), by those as well.  Splitting the
    volume between all of them keeps water from being counted twice when a
    drain spills onto a surface another drain has already flooded.
    """
    primary = network.road_drain_links.get(road)
    if primary is None:
        return 0.0

    secondaries = network.road_tertiary_drains.get(road)
    contributors = [primary] + [name for name in (secondaries or []) if name in network.drains]
    if not contributors:
        return 0.0
    share = 1.0 / len(contributors)
    return sum(
        share * hazard_result.drains[name].overflow_m3
        for name in contributors
        if name in hazard_result.drains
    )


def road_flood_depths(
    network: Network,
    hazard_result: HazardResult,
    upgrades: Sequence[str] = (),
) -> Dict[str, float]:
    """Standing-water depth in metres above the road surface, per road.

    Only the water that the linked drains actually spill counts; a road whose
    drains stay within capacity stays dry (depth 0.0).
    """
    upgrade_set = set(upgrades)
    depths: Dict[str, float] = {}
    for road in sorted(network.road_drain_links):
        drain_name = network.road_drain_links[road]
        if drain_name not in hazard_result.drains:
            continue
        upgrade_name = network.infrastructure_upgrades.get(road)
        if upgrade_name and upgrade_name in upgrade_set:
            depths[road] = 0.0
            continue
        depths[road] = spill_volume_on_road(network, hazard_result, road) / road_surface_area(network, road)
    return depths


def road_surface_area(network: Network, road: str) -> float:
    """Flooded surface of a road in m2: explicit area, else length x width."""
    area = network.road_areas_m2.get(road) or 0.0
    if area > 0:
        return area
    length = network.road_lengths_m.get(road, 0.0)
    if length > 0:
        return length * config.DEFAULT_ROAD_WIDTH_M
    return config.DEFAULT_ROAD_AREA_M2


def road_states(
    network: Network,
    hazard_result: HazardResult,
    upgrades: Sequence[str] = (),
) -> Dict[str, str]:
    """Deterministic state per road, driven by flood depth over the threshold.

    Roads the model knows nothing about (no drain link) are not reported at
    all, so an unmapped surface is never silently treated as passable.
    """
    depths = road_flood_depths(network, hazard_result, upgrades)
    states: Dict[str, str] = {}
    for road in sorted(depths):
        depth = depths[road]
        if depth >= config.ROAD_FLOOD_DEPTH_THRESHOLD_M - _EPS:
            states[road] = STATE_FAILED
        elif depth > 0.0:
            states[road] = STATE_STRESSED
        else:
            states[road] = STATE_NORMAL
    return states


def blocked_roads(
    network: Network,
    hazard_result: HazardResult,
    upgrades: Sequence[str] = (),
) -> set:
    """Roads whose flood depth passes the impassability threshold."""
    return {r for r, s in road_states(network, hazard_result, upgrades).items() if s == STATE_FAILED}


def power_nodes_in_use(network: Network) -> set:
    """Power nodes that at least one pump or critical service depends on."""
    graph = network.graph
    used = set()
    for power_name, dependents in (network.pump_power_links or {}).items():
        if any(dependent in network.drains for dependent in dependents):
            used.add(power_name)
    if graph is None:
        return used
    for node, data in graph.nodes(data=True):
        if data.get(config.LAYER_ATTRIBUTE) == config.LAYER_CRITICAL_SERVICE and data.get("power"):
            used.add(data["power"])
    for source, target, data in graph.edges(data=True):
        if data.get("link") == "power":
            for endpoint in (source, target):
                if graph.nodes[endpoint].get(config.LAYER_ATTRIBUTE) == config.LAYER_POWER:
                    used.add(endpoint)
    return used


def power_states(
    network: Network,
    failed_power: Sequence[str] = (),
    upgrades: Sequence[str] = (),
) -> Dict[str, str]:
    """State per power node.

    A substation fails deterministically when the load it carries reaches its
    capacity, or when it is carrying nothing useful at all -- an idle
    substation is reported as failed rather than silently healthy.  A
    substation whose upgrade is in ``upgrades`` is always normal.
    """
    graph = network.graph
    upgrade_set = set(upgrades)
    failed = set(failed_power)
    states: Dict[str, str] = {}
    if graph is None:
        return states
    in_use = power_nodes_in_use(network)
    for node, data in sorted(graph.nodes(data=True), key=lambda item: str(item[0])):
        if data.get(config.LAYER_ATTRIBUTE) != config.LAYER_POWER:
            continue
        upgrade_name = data.get(config.UPGRADE_ATTRIBUTE) or network.infrastructure_upgrades.get(node)
        if upgrade_name and upgrade_name in upgrade_set:
            states[node] = STATE_NORMAL
            continue
        if node in failed:
            states[node] = STATE_FAILED
            continue
        capacity = data.get("capacity_mw")
        load = data.get("load_mw", data.get("demand_mw"))
        if capacity is not None and float(capacity) <= 0.0:
            states[node] = STATE_FAILED
        elif capacity:
            states[node] = utilised_state(float(load or 0.0) / float(capacity))
        elif node not in in_use:
            states[node] = STATE_FAILED
        else:
            states[node] = STATE_NORMAL
    return states


def failed_power_nodes(network: Network, failed_power: Sequence[str] = (), upgrades: Sequence[str] = ()) -> set:
    states = power_states(network, failed_power, upgrades)
    return {n for n, s in states.items() if s == STATE_FAILED}


# ---------------------------------------------------------------------------
# Graph adapter: read the layers straight out of a networkx graph
# ---------------------------------------------------------------------------


def network_from_graph(graph: Any) -> Network:
    """Build the routing catalogue from a layered networkx graph.

    Drainage nodes carry the routing attributes (``capacity_m3s``,
    ``storage_m3``, ``area_ha``, ``node_type``), the chain is expressed with
    ``upstream`` / ``downstream`` names, and the cross-layer links are either
    node attributes (``drain=``, ``power=``) or edges (``link="drain"``,
    ``link="power"``).  Anything missing falls back to the values in
    :mod:`src.config`.
    """
    drains: Dict[str, Drain] = {}
    road_drain_links: Dict[str, str] = {}
    pump_power_links: Dict[str, List[str]] = {}
    road_lengths_m: Dict[str, float] = {}
    road_areas_m2: Dict[str, float] = {}
    road_tertiary_drains: Dict[str, List[str]] = {}
    facility_access: Dict[str, str] = {}
    facility_drains: Dict[str, str] = {}
    drain_upgrades: Dict[str, str] = {}
    infrastructure_upgrades: Dict[str, str] = {}
    entry_node: Optional[str] = None

    if graph is None:
        return Network()

    for node, data in sorted(graph.nodes(data=True), key=lambda item: str(item[0])):
        layer = data.get(config.LAYER_ATTRIBUTE)
        if layer == config.LAYER_DRAINAGE:
            drains[node] = Drain(
                name=node,
                capacity_m3s=float(data.get("capacity_m3s", config.DEFAULT_DRAIN_CAPACITY_M3S)),
                storage_m3=float(data.get("storage_m3", config.DEFAULT_DRAIN_STORAGE_M3)),
                area_ha=float(data.get("area_ha", 0.0)),
                upstream=data.get("upstream"),
                downstream=data.get("downstream"),
                power_dependency=data.get("power") or data.get("power_dependency"),
                upgrade=data.get(config.UPGRADE_ATTRIBUTE),
                node_type=data.get(config.NODE_TYPE_ATTRIBUTE),
            )
            if data.get(config.UPGRADE_ATTRIBUTE):
                drain_upgrades[node] = data[config.UPGRADE_ATTRIBUTE]
            if drains[node].power_dependency:
                pump_power_links.setdefault(drains[node].power_dependency, []).append(node)
        elif layer == config.LAYER_ROAD:
            road_lengths_m[node] = float(data.get("length_m", 0.0))
            road_areas_m2[node] = float(data.get("area_m2", 0.0))
            if data.get(config.DRAIN_LINK_ATTRIBUTE):
                road_drain_links[node] = data[config.DRAIN_LINK_ATTRIBUTE]
        else:
            if layer == config.LAYER_CRITICAL_SERVICE:
                if data.get("road"):
                    facility_access[node] = data["road"]
                if data.get(config.DRAIN_LINK_ATTRIBUTE):
                    facility_drains[node] = data[config.DRAIN_LINK_ATTRIBUTE]
        if data.get(config.UPGRADE_ATTRIBUTE):
            infrastructure_upgrades.setdefault(node, data[config.UPGRADE_ATTRIBUTE])
        if data.get("tertiary_drain"):
            primary = data.get(config.DRAIN_LINK_ATTRIBUTE)
            tertiary = data["tertiary_drain"]
            road_tertiary_drains[node] = (
                list(tertiary) if isinstance(tertiary, (list, tuple, set)) else [tertiary]
            )
            if primary:
                road_drain_links.setdefault(node, primary)
        elif data.get(config.DRAIN_LINK_ATTRIBUTE):
            extra = data.get("feeds_road")
            if extra:
                road_tertiary_drains.setdefault(extra, []).append(node)

    node_layer = {node: data.get(config.LAYER_ATTRIBUTE) for node, data in graph.nodes(data=True)}

    def _is_drain(name: Any) -> bool:
        return node_layer.get(name) == config.LAYER_DRAINAGE

    def _is_road(name: Any) -> bool:
        return node_layer.get(name) == config.LAYER_ROAD

    def _is_power(name: Any) -> bool:
        return node_layer.get(name) == config.LAYER_POWER

    for source, target, data in sorted(graph.edges(data=True), key=lambda e: (str(e[0]), str(e[1]))):
        kind = data.get("link")
        if kind == "drain" or (data.get(config.DRAIN_LINK_ATTRIBUTE) and kind is None):
            if _is_road(source) and _is_drain(target):
                road, drain_name = source, target
            elif _is_road(target) and _is_drain(source):
                road, drain_name = target, source
            elif _is_road(source):
                road, drain_name = source, data.get(config.DRAIN_LINK_ATTRIBUTE)
            elif _is_road(target):
                road, drain_name = target, data.get(config.DRAIN_LINK_ATTRIBUTE)
            else:  # fall back to the declared order for graphs without layers
                road, drain_name = source, data.get(config.DRAIN_LINK_ATTRIBUTE) or target
            road_drain_links.setdefault(road, drain_name)
            road_lengths_m.setdefault(road, float(data.get("length_m", 0.0)))
            road_areas_m2.setdefault(road, float(data.get("area_m2", 0.0)))
        elif kind == "power" or (data.get(config.POWER_LINK_ATTRIBUTE) and kind is None):
            if _is_power(source):
                power_name, dependent = source, target
            elif _is_power(target):
                power_name, dependent = target, source
            else:  # fall back to the declared order for graphs without layers
                power_name, dependent = target, source
            pump_power_links.setdefault(power_name, []).append(dependent)
            if dependent in drains and drains[dependent].power_dependency is None:
                # a pump drain is powered by the substation it links to
                drains[dependent].power_dependency = power_name
        elif kind == "access":
            # a facility hangs off a road: link the facility to the road node
            if _is_road(source):
                facility_access.setdefault(target, source)
            elif _is_road(target):
                facility_access.setdefault(source, target)
        if data.get(config.ENTRY_ATTRIBUTE) and entry_node is None:
            entry_node = source
        if data.get(config.UPGRADE_ATTRIBUTE):
            infrastructure_upgrades.setdefault(source, data[config.UPGRADE_ATTRIBUTE])

    network = Network(
        graph=graph,
        drains=drains,
        road_drain_links=road_drain_links,
        pump_power_links=pump_power_links,
        road_lengths_m=road_lengths_m,
        road_areas_m2=road_areas_m2,
        road_tertiary_drains=road_tertiary_drains,
        facility_access=facility_access,
        facility_drains=facility_drains,
        entry_node=entry_node or (config.DEFAULT_ENTRY_NODE if graph.has_node(config.DEFAULT_ENTRY_NODE) else None),
        drain_upgrades=drain_upgrades,
        infrastructure_upgrades=infrastructure_upgrades,
    )
    return network


def failed_drains_from_graph(
    network: Network,
    hazard: Hazard,
    failed_drain: Optional[str],
    failed_power: Sequence[str] = (),
    upgrades: Sequence[str] = (),
) -> HazardResult:
    """Convenience wrapper used by the cascade engine for sensitivity runs."""
    protected = [
        name
        for name, upgrade_name in network.drain_upgrades.items()
        if upgrade_name and upgrade_name in set(upgrades)
    ]
    return route_drainage(
        network,
        hazard,
        failed_drains=[failed_drain] if failed_drain else [],
        failed_power=list(failed_power),
        protected_drains=protected,
    )


__all__ = [
    "ASSET_STATES",
    "STATE_NORMAL",
    "STATE_STRESSED",
    "STATE_FAILED",
    "Drain",
    "DrainResult",
    "Hazard",
    "HazardResult",
    "Network",
    "blocked_roads",
    "failed_drains_from_graph",
    "failed_power_nodes",
    "network_from_graph",
    "peak_flow_m3s",
    "power_states",
    "road_flood_depths",
    "road_states",
    "route_drainage",
    "runoff_volume_m3",
    "topological_drain_order",
    "utilised_state",
]
