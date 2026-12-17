"""Deterministic four-step cascade over the layered infrastructure graph.

Steps
-----
``t0_baseline``
    Nothing fails.  Rainfall is routed through the drainage chain and the
    baseline service loss (usually zero) is recorded.
``t1_direct_stress``
    The rain lands on every drain at once: utilisation, storage filling and
    overflow are computed, and each drain, road, substation and facility is
    classified as ``normal``, ``stressed`` or ``failed``.
``t2_cascade``
    Overflow from a drain blocks the roads linked to it; a failed power node
    stops the pumps and clinics linked to it; a facility with no road path from
    the entry node is unreachable.
``t3_service_impact``
    Service loss = sum of the priority weights of the facilities that are
    unreachable, unpowered or over capacity.

Public entry point
------------------
``evaluate(network, hazard, upgrades)`` returns a plain result object and never
mutates the graph, the hazard or the upgrade set.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set

import networkx as nx

from src import config, hazard_model, heat_model, topology
from src.hazard_model import (
    STATE_FAILED,
    STATE_NORMAL,
    STATE_STRESSED,
    Hazard,
    HazardResult,
    Network,
    network_from_graph,
)
from src.heat_model import Heat

__all__ = [
    "CascadeResult",
    "T0_BASELINE",
    "T1_DIRECT_STRESS",
    "T2_CASCADE",
    "T3_SERVICE_IMPACT",
    "EVALUATION_STEPS",
    "evaluate",
    "evaluate_heat",
    "cascade_scores",
    "facility_priority",
]

T0_BASELINE = "t0_baseline"
T1_DIRECT_STRESS = "t1_direct_stress"
T2_CASCADE = "t2_cascade"
T3_SERVICE_IMPACT = "t3_service_impact"

EVALUATION_STEPS = (T0_BASELINE, T1_DIRECT_STRESS, T2_CASCADE, T3_SERVICE_IMPACT)

_EPS = 1e-9


# ---------------------------------------------------------------------------
# Result container
# ---------------------------------------------------------------------------


@dataclass
class CascadeResult:
    """Everything the four steps produced, in JSON-friendly form."""

    hazard: Dict[str, Any] = field(default_factory=dict)
    baseline_service_loss: float = 0.0
    direct_service_loss: float = 0.0
    service_loss: float = 0.0
    total_priority_weight: float = 0.0

    drain_utilisation: Dict[str, float] = field(default_factory=dict)
    drain_overflow_m3: Dict[str, float] = field(default_factory=dict)
    drain_states: Dict[str, str] = field(default_factory=dict)

    blocked_roads: Set[str] = field(default_factory=set)
    reachable_nodes: Set[str] = field(default_factory=set)

    power_states: Dict[str, str] = field(default_factory=dict)
    failed_power_nodes: Set[str] = field(default_factory=set)

    facility_states: Dict[str, str] = field(default_factory=dict)
    unpowered_facilities: Set[str] = field(default_factory=set)
    unreachable_facilities: Set[str] = field(default_factory=set)
    over_capacity_facilities: Set[str] = field(default_factory=set)
    lost_facilities: Set[str] = field(default_factory=set)
    lost_priority_weight: Dict[str, float] = field(default_factory=dict)

    stopped_pumps: Set[str] = field(default_factory=set)
    heat_states: Dict[str, str] = field(default_factory=dict)
    #: available capacity per derated asset, in the asset's own capacity unit
    derated_capacity: Dict[str, float] = field(default_factory=dict)
    #: share of nominal capacity lost per derated asset, dimensionless in [0, 1]
    derated_fraction: Dict[str, float] = field(default_factory=dict)
    upgrade_effects: Dict[str, int] = field(default_factory=dict)
    steps: Dict[str, Any] = field(default_factory=dict)

    # ------------------------------------------------------------------
    def service_loss_breakdown(self) -> Dict[str, float]:
        return dict(self.lost_priority_weight)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "hazard": self.hazard,
            "baseline_service_loss": self.baseline_service_loss,
            "direct_service_loss": self.direct_service_loss,
            "service_loss": self.service_loss,
            "total_priority_weight": self.total_priority_weight,
            "drain_utilisation": self.drain_utilisation,
            "drain_overflow_m3": self.drain_overflow_m3,
            "drain_states": self.drain_states,
            "blocked_roads": sorted(self.blocked_roads),
            "reachable_nodes": sorted(self.reachable_nodes),
            "power_states": self.power_states,
            "failed_power_nodes": sorted(self.failed_power_nodes),
            "facility_states": self.facility_states,
            "unpowered_facilities": sorted(self.unpowered_facilities),
            "unreachable_facilities": sorted(self.unreachable_facilities),
            "over_capacity_facilities": sorted(self.over_capacity_facilities),
            "lost_facilities": sorted(self.lost_facilities),
            "lost_priority_weight": dict(self.lost_priority_weight),
            "stopped_pumps": sorted(self.stopped_pumps),
            "heat_states": dict(self.heat_states),
            "derated_capacity": dict(self.derated_capacity),
            "derated_fraction": dict(self.derated_fraction),
            "upgrade_effects": dict(self.upgrade_effects),
            "steps": self.steps,
        }


# ---------------------------------------------------------------------------
# Read-only graph helpers (never call G.add_*/remove_* here)
# ---------------------------------------------------------------------------


def _layer_nodes(graph: Any, layer: str) -> List[str]:
    return [
        node
        for node, data in graph.nodes(data=True)
        if data.get(config.LAYER_ATTRIBUTE) == layer
    ]


def facility_priority(graph: Any, node: Any) -> float:
    """Priority weight of a critical service, explicit attribute first."""
    data = graph.nodes[node]
    if data.get("priority_weight") is not None:
        return float(data["priority_weight"])
    if data.get("priority") is not None:
        return float(data["priority"])
    service_type = data.get("service_type", data.get("type"))
    return float(config.DEFAULT_PRIORITY_WEIGHTS.get(service_type, config.DEFAULT_PRIORITY_WEIGHT))


def _road_view(graph: Any) -> set:
    """Road segments the reachability walk may traverse."""
    segments = set()
    for source, target, data in graph.edges(data=True):
        if data.get("link"):
            continue  # cross-layer dependency edge, not a path
        if graph.nodes[source].get(config.LAYER_ATTRIBUTE) != config.LAYER_ROAD:
            continue
        if graph.nodes[target].get(config.LAYER_ATTRIBUTE) != config.LAYER_ROAD:
            continue
        segments.add((source, target))
    return segments


def _power_view(graph: Any) -> set:
    """Power distribution edges between power nodes."""
    segments = set()
    for source, target, data in graph.edges(data=True):
        if data.get("link"):
            continue
        if graph.nodes[source].get(config.LAYER_ATTRIBUTE) != config.LAYER_POWER:
            continue
        if graph.nodes[target].get(config.LAYER_ATTRIBUTE) != config.LAYER_POWER:
            continue
        segments.add((source, target))
    return segments


def _center_of(graph: Any, facility: Any, network: Network) -> Optional[Any]:
    """Access point of a facility: the road node it hangs off."""
    if network.facility_access.get(facility):
        return network.facility_access[facility]
    if graph.nodes[facility].get("road"):
        return graph.nodes[facility]["road"]
    neighbors = [
        n
        for n in graph.neighbors(facility)
        if graph.nodes[n].get(config.LAYER_ATTRIBUTE) == config.LAYER_ROAD
    ]
    if neighbors:
        return sorted(neighbors, key=str)[0]
    return None


def _facility_drain(graph: Any, facility: Any, network: Network) -> Optional[Any]:
    if network.facility_drains.get(facility):
        return network.facility_drains[facility]
    data = graph.nodes[facility]
    if data.get(config.DRAIN_LINK_ATTRIBUTE):
        return data[config.DRAIN_LINK_ATTRIBUTE]
    for neighbor in graph.neighbors(facility):
        if graph.nodes[neighbor].get(config.LAYER_ATTRIBUTE) == config.LAYER_DRAINAGE:
            return neighbor
        edge = graph.edges[facility, neighbor]
        if edge.get(config.DRAIN_LINK_ATTRIBUTE):
            return neighbor
    return None


def _facility_power(graph: Any, facility: Any, network: Network) -> Optional[Any]:
    """Substation a critical service depends on, explicit attribute first.

    When a facility links several substations the catalogue keeps the last one
    declared, so the scan fallback is only reached for graphs built by hand.
    """
    if network.facility_power_links.get(facility):
        return network.facility_power_links[facility]
    data = graph.nodes[facility]
    if data.get(config.POWER_LINK_ATTRIBUTE):
        return data[config.POWER_LINK_ATTRIBUTE]
    for neighbor in sorted(graph.neighbors(facility), key=str, reverse=True):
        edge = graph.edges[facility, neighbor]
        if edge.get("link") == config.POWER_LINK_ATTRIBUTE:
            return neighbor
    for neighbor in sorted(graph.neighbors(facility), key=str, reverse=True):
        if graph.nodes[neighbor].get(config.LAYER_ATTRIBUTE) == config.LAYER_POWER:
            return neighbor
    return None


def _edge_segments(graph: Any, blocked: Iterable[Any]) -> set:
    """Remaining traversable master edges once blocked roads are removed.

    ``blocked`` holds road node names, so a segment is impassable when either
    of its endpoints is a blocked road node.
    """
    blocked_nodes = set(blocked)
    segments = {(u, v) for u, v, d in graph.edges(data=True) if not d.get("link")}
    return {
        edge
        for edge in segments
        if edge[0] not in blocked_nodes and edge[1] not in blocked_nodes
    }


def _baseline_risk(graph: Any) -> Dict[Any, str]:
    """Intrinsic risk flags for facilities that need no storm to be lost."""
    risk: Dict[Any, str] = {}
    for node in _layer_nodes(graph, config.LAYER_CRITICAL_SERVICE):
        data = graph.nodes[node]
        if data.get("power") and data["power"] in (data.get("power_offline") or ()):
            risk[node] = "unpowered"
        if data.get("baseline_lost"):
            risk[node] = "unreachable"
    return risk


# ---------------------------------------------------------------------------
# The four steps
# ---------------------------------------------------------------------------


def _step_t0(network: Network, hazard: Hazard, _context: Dict[str, Any]) -> Dict[str, Any]:
    """Baseline: no failures, no storm effects, intrinsic outages only."""
    graph = network.graph
    totals = {
        "service_loss": 0.0,
        "lost_facilities": [],
        "resource_usage": {"runoff_volume_m3": hazard.runoff_volume(), "peak_flow_m3s": hazard.peak_flow()},
    }
    if graph is None:
        return totals
    for node, reason in sorted(_baseline_risk(graph).items(), key=lambda item: str(item[0])):
        totals["service_loss"] += facility_priority(graph, node)
        totals["lost_facilities"].append({"facility": node, "reason": reason})
    return totals


def power_states_with_offline_voltage(
    network: Network,
    upgrades: Sequence[str] = (),
    capacity_overrides: Optional[Dict[str, float]] = None,
) -> Dict[str, str]:
    """``hazard_model.power_states`` plus substations flagged offline in the graph."""
    states = hazard_model.power_states(
        network, upgrades=upgrades, capacity_overrides=capacity_overrides
    )
    graph = network.graph
    if graph is None:
        return states
    for node, data in graph.nodes(data=True):
        if data.get(config.LAYER_ATTRIBUTE) != config.LAYER_POWER:
            continue
        if node not in states:
            continue
        if data.get("baseline_failed") or data.get("offline"):
            states[node] = STATE_FAILED
    return states


def _heat_capacity_overrides(network: Network, context: Dict[str, Any]) -> Dict[str, float]:
    """Effective capacity per heat-sensitive asset, after any heat derating.

    Returns only the assets whose capacity the heat rule actually reduced, so
    an absent heat hazard (or an unmarked network) leaves the engine's
    behaviour byte-identical to the rainfall-only path.
    """
    graph = network.graph
    heat: Optional[Heat] = context.get("heat")
    if heat is None or graph is None:
        return {}

    heat_result = heat_model.evaluate_heat(graph, heat, context.get("upgrades") or ())
    context["heat_result"] = heat_result

    overrides: Dict[str, float] = {}
    for name, asset in heat_result.assets.items():
        if asset.available_capacity is None:
            continue
        nominal = asset.nominal_capacity
        if nominal is None:
            continue
        if asset.available_capacity < nominal - _EPS:
            overrides[name] = asset.available_capacity
    return overrides


def _is_upgraded_power(graph: Any, network: Network, node: Any, upgrades: Iterable[str]) -> bool:
    """True when a power node is protected by an upgrade in ``upgrades``."""
    upgrade_set = set(upgrades)
    if not upgrade_set or graph is None:
        return False
    data = graph.nodes[node] if graph.has_node(node) else {}
    upgrade_name = data.get(config.UPGRADE_ATTRIBUTE) or network.infrastructure_upgrades.get(node)
    return bool(upgrade_name) and upgrade_name in upgrade_set


def _step_t1(network: Network, hazard: Hazard, context: Dict[str, Any]) -> Dict[str, Any]:
    """Direct stress: route the rain and classify every asset."""
    graph = network.graph
    upgrades = context["upgrades"]

    # heat first: a heat derated asset has less capacity to work with, so its
    # classification is computed from the reduced value.
    capacity_overrides = _heat_capacity_overrides(network, context)

    # power next: a substation that fails on its own (zero capacity, offline)
    # must stop the pumps it feeds before the rain is routed.
    power = power_states_with_offline_voltage(network, upgrades, capacity_overrides)
    for node in sorted(context.get("failed_power") or (), key=str):
        if _is_upgraded_power(graph, network, node, upgrades):
            continue  # an upgraded substation cannot be forced to fail
        power[node] = STATE_FAILED
    if graph is not None:
        for node in sorted(_layer_nodes(graph, config.LAYER_POWER), key=str):
            power.setdefault(node, STATE_NORMAL)
    failed_power = {n for n, s in power.items() if s == STATE_FAILED}
    context["failed_power_nodes"] = failed_power

    hazard_result: HazardResult = hazard_model.route_drainage(
        network,
        hazard,
        failed_drains=sorted(context.get("failed_drains") or ()),
        failed_power=sorted(failed_power),
        protected_drains=sorted(context.get("protected_drains") or ()),
        area_overrides=context.get("area_overrides"),
        capacity_factors=context.get("drain_capacity_factors"),
        active_measures=sorted(upgrades, key=str),
    )
    context["hazard_result"] = hazard_result

    stopped_pumps = sorted(
        name
        for name, drain in network.drains.items()
        if drain.node_type == config.PUMP_NODE_TYPE
        and not hazard_result.drains[name].pumped
    )
    context["stopped_pumps"] = stopped_pumps

    heat_result = context.get("heat_result")
    return {
        "runoff_volume_m3": hazard_result.total_runoff_volume_m3,
        "peak_flow_m3s": hazard_result.total_peak_flow_m3s,
        "drains": {n: d.as_dict() for n, d in hazard_result.drains.items()},
        "total_passed_m3": hazard_result.total_passed_m3,
        "total_stored_m3": hazard_result.total_stored_m3,
        "total_overflow_m3": hazard_result.total_overflow_m3,
        "discharged_m3": hazard_result.draining_out_of_system_m3,
        "drain_order": list(hazard_result.drain_order),
        "drain_utilisation": {n: d.utilisation for n, d in hazard_result.drains.items()},
        "drain_states": dict(hazard_result.asset_states),
        "overflow_m3": hazard_result.overflow_by_drain(),
        "mass_balance_residual_m3": hazard_result.mass_balance_residual_m3,
        "power_states": dict(power),
        "failed_power_nodes": sorted(failed_power),
        "stopped_pumps": stopped_pumps,
        "heat_states": dict(heat_result.asset_states) if heat_result is not None else {},
        "derated_capacity": dict(heat_result.derated) if heat_result is not None else {},
        "derated_fraction": dict(heat_result.derated_fraction) if heat_result is not None else {},
    }


def _failure_blocked_roads(network: Network, context: Dict[str, Any]) -> Set[Any]:
    """Roads closed by a structural failure rather than by drain overflow.

    A drain that has failed outright cannot convey anything, so the roads
    linked to it are impassable; a road that has itself failed is impassable.
    """
    failed_drains = set(context.get("failed_drains") or ())
    failed_roads = set(context.get("failed_roads") or ())
    blocked: Set[Any] = set(failed_roads)  # with or without a linked drain
    for road, drain_name in (network.road_drain_links or {}).items():
        if road in failed_roads or drain_name in failed_drains:
            blocked.add(road)
    return blocked


def _step_t2(network: Network, hazard: Hazard, context: Dict[str, Any]) -> Dict[str, Any]:
    """Cascade: blocked roads, dead pumps, powerless clinics, lost access."""
    graph = network.graph
    upgrades = context["upgrades"]
    hazard_result: HazardResult = context["hazard_result"]

    blocked = hazard_model.blocked_roads(
        network, hazard_result, upgrades, context.get("road_overflow_threshold_m3")
    ) if graph is not None else set()
    # a structurally failed drain blocks the roads linked to it, and a failed
    # road is impassable in its own right, independently of any rainfall.
    blocked = blocked | _failure_blocked_roads(network, context)
    context["blocked_roads"] = blocked

    if graph is None:
        return {"blocked_roads": [], "reachable_nodes": []}

    # -- power dependency of facilities -----------------------------------
    unpowered: Set[Any] = set()
    baseline = _baseline_risk(graph)
    for node in _layer_nodes(graph, config.LAYER_CRITICAL_SERVICE):
        power_name = _facility_power(graph, node, network)
        if power_name in context["failed_power_nodes"]:
            unpowered.add(node)
        elif baseline.get(node) == "unpowered":
            unpowered.add(node)
    context["unpowered_facilities"] = unpowered

    # -- road reachability from the entry node ----------------------------
    entry = network.entry_node
    if entry is None:
        entry = _default_entry(graph)
    view = nx.Graph()
    view.add_nodes_from(graph.nodes())
    view.add_edges_from(_edge_segments(graph, blocked))
    if entry is not None and view.has_node(entry):
        reachable = set(nx.node_connected_component(view, entry))
    else:  # no entry point -> nothing is reachable by road
        reachable = set()
    context["reachable_nodes"] = reachable

    unreachable: Set[Any] = set()
    for node, data in graph.nodes(data=True):
        if data.get(config.LAYER_ATTRIBUTE) != config.LAYER_CRITICAL_SERVICE:
            continue
        if baseline.get(node) == "unreachable" or node not in reachable:
            unreachable.add(node)
        else:
            center = _center_of(graph, node, network)
            if center is None or center not in reachable:
                unreachable.add(node)
    context["unreachable_facilities"] = unreachable

    # -- over capacity ----------------------------------------------------
    over_capacity: Set[Any] = set()
    for node in _layer_nodes(graph, config.LAYER_CRITICAL_SERVICE):
        data = graph.nodes[node]
        capacity = data.get("capacity")
        load = data.get("load", data.get("demand"))
        if capacity is not None:
            capacity = float(capacity)
            utilisation = float(load or 0.0) / capacity if capacity > 0 else float("inf")
            if utilisation >= config.FACILITY_OVER_CAPACITY_UTILISATION - _EPS:
                over_capacity.add(node)
            continue
        drain_name = _facility_drain(graph, node, network)
        drain = hazard_result.drains.get(drain_name) if drain_name else None
        if drain is not None and drain.overflow_m3 > 0.0:
            # assumed: a flooded site drain pushes the facility over its
            # capacity threshold once the overflow exceeds one capacity volume.
            if drain.overflow_m3 >= drain.capacity_m3s * hazard.duration_hours * 3600.0:
                over_capacity.add(node)
    context["over_capacity_facilities"] = over_capacity

    return {
        "blocked_roads": sorted(blocked),
        "unpowered_facilities": sorted(unpowered),
        "unreachable_facilities": sorted(unreachable),
        "over_capacity_facilities": sorted(over_capacity),
        "reachable_nodes": sorted(reachable),
        "entry_node": entry,
    }


def _step_t3(network: Network, hazard: Hazard, context: Dict[str, Any]) -> Dict[str, Any]:
    """Service impact: weight every facility that is unreachable/unpowered/over capacity."""
    graph = network.graph
    if graph is None:
        return {"service_loss": 0.0, "lost_facilities": [], "lost_priority_weight": {}}

    lost: Set[Any] = set()
    reasons: Dict[Any, List[str]] = {}
    for label, group in (
        ("unreachable", context.get("unreachable_facilities") or set()),
        ("unpowered", context.get("unpowered_facilities") or set()),
        ("over_capacity", context.get("over_capacity_facilities") or set()),
    ):
        for node in sorted(group, key=str):
            lost.add(node)
            reasons.setdefault(node, []).append(label)

    weights: Dict[str, float] = {}
    for node in sorted(lost, key=str):
        weights[str(node)] = facility_priority(graph, node)

    states: Dict[str, str] = {}
    for node in _layer_nodes(graph, config.LAYER_CRITICAL_SERVICE):
        states[str(node)] = STATE_FAILED if node in lost else STATE_NORMAL

    context["lost_facilities"] = lost
    context["lost_priority_weight"] = weights
    return {
        "service_loss": float(sum(weights.values())),
        "lost_facilities": [
            {"facility": str(node), "priority_weight": weights[str(node)], "reasons": reasons.get(node, [])}
            for node in sorted(lost, key=str)
        ],
        "lost_priority_weight": weights,
        "facility_states": states,
    }


# ---------------------------------------------------------------------------
# Evaluation driver
# ---------------------------------------------------------------------------


def _default_entry(graph: Any) -> Optional[Any]:
    """Entry node: explicit flag first, then the graph's leftmost road node."""
    for source, _target, data in graph.edges(data=True):
        if data.get(config.ENTRY_ATTRIBUTE) and graph.nodes[source].get(config.LAYER_ATTRIBUTE) == config.LAYER_ROAD:
            return source
    for node, data in sorted(graph.nodes(data=True), key=lambda item: str(item[0])):
        if data.get(config.LAYER_ATTRIBUTE) == config.LAYER_ROAD:
            return node
    if graph.has_node(config.DEFAULT_ENTRY_NODE):
        return config.DEFAULT_ENTRY_NODE
    return None


def _validate_rain_depth_mm(rain_depth_mm: Any) -> float:
    """Coerce a rainfall depth to a finite, non-negative number of millimetres.

    Rainfall depth is a depth of water, so a negative or non-finite value is a
    caller error rather than a weather event.  ``NaN`` in particular used to
    pass straight through: every comparison against it is false, so the storm
    silently produced no runoff at all and the run reported a clean catchment.
    """
    if isinstance(rain_depth_mm, bool) or not isinstance(rain_depth_mm, (int, float)):
        raise TypeError(
            f"rain_depth_mm must be a number of millimetres, got {type(rain_depth_mm).__name__}"
        )
    depth = float(rain_depth_mm)
    if not math.isfinite(depth):
        raise ValueError(f"rain_depth_mm must be finite, got {rain_depth_mm!r}")
    if depth < 0.0:
        raise ValueError(f"rain_depth_mm must not be negative, got {rain_depth_mm!r}")
    return depth


def _resolve_network(network: Any) -> Network:
    if isinstance(network, Network):
        return network
    # A multi-graph can hold several parallel edges between the same pair of
    # nodes, and its edge views are keyed, so ``graph.edges[u, v]`` returns a
    # dict-of-keys rather than one attribute mapping.  The engine reads edges
    # that way throughout, which surfaced as a bare "not enough values to unpack"
    # from deep inside the cascade.  Reject the shape up front instead.
    if isinstance(network, (nx.MultiGraph, nx.MultiDiGraph)):
        raise TypeError(
            "network must be a simple graph (nx.Graph / nx.DiGraph); "
            "networkx multi-graphs are not supported because parallel edges "
            "are ambiguous for this model"
        )
    if isinstance(network, nx.Graph):
        return network_from_graph(network)
    raise TypeError("network must be a networkx.Graph or a hazard_model.Network")


def _run_steps(network: Network, hazard: Hazard, context: Dict[str, Any]) -> Dict[str, Any]:
    """Execute t0 -> t1 -> t2 -> t3 in order, feeding each step's context."""
    return {
        T0_BASELINE: _step_t0(network, hazard, context),
        T1_DIRECT_STRESS: _step_t1(network, hazard, context),
        T2_CASCADE: _step_t2(network, hazard, context),
        T3_SERVICE_IMPACT: _step_t3(network, hazard, context),
    }


def _heat_result(context: Dict[str, Any]) -> heat_model.HeatResult:
    """Heat result of this run, or an empty one when no heat hazard was given."""
    result = context.get("heat_result")
    return result if result is not None else heat_model.HeatResult()


def _direct_service_loss(graph: Any, context: Dict[str, Any]) -> float:
    """Impact tally using the t1/t2 findings only (no third-order effects)."""
    if graph is None:
        return 0.0
    lost = set(context.get("over_capacity_facilities") or ())
    for node in sorted(context.get("unpowered_facilities") or (), key=str):
        lost.add(node)
    return float(sum(facility_priority(graph, node) for node in lost))


def evaluate(
    network: Any,
    hazard: Hazard,
    upgrades: Optional[Iterable[str]] = None,
    heat: Optional[Heat] = None,
    failed_roads: Iterable[Any] = (),
    failed_power: Iterable[Any] = (),
    drain_capacity_factors: Optional[Dict[str, float]] = None,
    road_overflow_threshold_m3: Optional[float] = None,
) -> CascadeResult:
    """Run the full cascade and return the result.  No side effects.

    ``upgrades`` is a set of upgrade names; any drain or infrastructure node
    carrying a matching ``upgrade`` attribute is treated as hardened (it cannot
    fail) for this run.  Passing ``None`` means "no upgrades".

    The remaining arguments add other stresses to the same cascade: ``heat``
    derates heat-sensitive assets, ``failed_roads`` and ``failed_power`` are
    assets another rule has already failed, ``drain_capacity_factors`` scales
    drain capacity, and ``road_overflow_threshold_m3`` overrides the configured
    road-blocking threshold.  A hardened substation or drain ignores them; a
    failed road stays closed, since hardening it only protects against overflow.
    """
    if not isinstance(hazard, Hazard):
        raise TypeError("hazard must be a hazard_model.Hazard")

    resolved = _resolve_network(network)
    graph = resolved.graph

    upgrade_set: Set[str] = set(upgrades) if upgrades else set()
    protected_drains = {
        name
        for name, upgrade in resolved.drain_upgrades.items()
        if upgrade and upgrade in upgrade_set
    }
    # snapshots so the caller's objects are never mutated
    context: Dict[str, Any] = {
        "upgrades": upgrade_set,
        "protected_drains": protected_drains,
        "failed_drains": set(),
        "failed_power": set(failed_power),
        "failed_roads": set(failed_roads),
        "drain_capacity_factors": dict(drain_capacity_factors or {}),
        "road_overflow_threshold_m3": road_overflow_threshold_m3,
        "area_overrides": None,
        "graph": graph,
        "heat": heat,
    }
    context["entry_node"] = resolved.entry_node or (_default_entry(graph) if graph is not None else None)
    context["baseline"] = _baseline_risk(graph) if graph is not None else {}

    steps = _run_steps(resolved, hazard, context)
    heat_result = _heat_result(context)

    return CascadeResult(
        hazard=hazard.as_dict(),
        baseline_service_loss=steps[T0_BASELINE]["service_loss"],
        direct_service_loss=_direct_service_loss(graph, context),
        service_loss=steps[T3_SERVICE_IMPACT]["service_loss"],
        total_priority_weight=float(
            sum(facility_priority(graph, n) for n in _layer_nodes(graph, config.LAYER_CRITICAL_SERVICE))
        )
        if graph is not None
        else 0.0,
        drain_utilisation={n: d.utilisation for n, d in context["hazard_result"].drains.items()},
        drain_overflow_m3=context["hazard_result"].overflow_by_drain(),
        drain_states=dict(context["hazard_result"].asset_states),
        blocked_roads=set(context.get("blocked_roads") or ()),
        reachable_nodes=set(context.get("reachable_nodes") or ()),
        power_states=steps[T1_DIRECT_STRESS]["power_states"],
        failed_power_nodes=set(context.get("failed_power_nodes") or ()),
        facility_states=steps[T3_SERVICE_IMPACT]["facility_states"],
        unpowered_facilities=set(context.get("unpowered_facilities") or ()),
        unreachable_facilities=set(context.get("unreachable_facilities") or ()),
        over_capacity_facilities=set(context.get("over_capacity_facilities") or ()),
        lost_facilities=set(context.get("lost_facilities") or ()),
        lost_priority_weight=dict(context.get("lost_priority_weight") or {}),
        stopped_pumps=set(context.get("stopped_pumps") or ()),
        heat_states=dict(heat_result.asset_states),
        derated_capacity=dict(heat_result.derated),
        derated_fraction=dict(heat_result.derated_fraction),
        upgrade_effects={
            "protected_drains": len(protected_drains),
            "upgrades_applied": len(upgrade_set),
        },
        steps=steps,
    )


def evaluate_heat(
    network: Any,
    heat: Heat,
    upgrades: Optional[Iterable[str]] = None,
    rain_depth_mm: float = 0.0,
) -> CascadeResult:
    """Run the cascade driven by an ambient-temperature hazard instead of rain.

    The heat rule derates the capacity of heat-sensitive assets; the reduced
    capacity then propagates through the *existing* cascade unchanged:
    a substation that can no longer carry its load fails, the pumps it feeds
    stop, and the facilities depending on those pumps are lost.

    ``rain_depth_mm`` defaults to zero: a heat event is evaluated without a
    storm, so the two hazards stay separate and nothing about the rainfall path
    changes when heat is unused.  Passing a positive depth combines both.

    Read-only, deterministic, and validated the same way as :func:`evaluate`.
    """
    if not isinstance(heat, Heat):
        raise TypeError("heat must be a heat_model.Heat")

    depth_mm = _validate_rain_depth_mm(rain_depth_mm)
    result = evaluate(network, Hazard(rain_depth_mm=depth_mm), upgrades, heat=heat)
    # The scenario metadata must describe everything that was simulated, so a
    # combined event reports both halves.
    hazard_metadata: Dict[str, Any] = dict(heat.as_dict())
    hazard_metadata["rain_depth_mm"] = depth_mm
    result.hazard = hazard_metadata
    return result


def network_topology(network: Any) -> Optional[topology.Topology]:
    """The precomputable part of ``cascade_scores``: independent of storm and upgrades."""
    resolved = _resolve_network(network)
    graph = resolved.graph
    if graph is None:
        return None
    entry = resolved.entry_node or _default_entry(graph)
    return topology.build(entry, graph.nodes(), _edge_segments(graph, ()))


def cascade_scores(
    network: Any,
    hazard: Hazard,
    upgrades: Optional[Iterable[str]] = None,
    precomputed: Optional[topology.Topology] = None,
) -> Dict[str, float]:
    """Cascade score of every asset = service loss when that asset alone fails.

    Same results as :func:`cascade_scores_by_rerun`, which runs the cascade once
    per asset.  Here the storm-free facts are worked out once: a road's failure
    cuts off what it dominates, a substation's failure loses what depends on it,
    and only a drain linked to several roads needs its own reachability walk.

    ``precomputed`` is the result of :func:`network_topology` for this network.
    """
    resolved = _resolve_network(network)
    graph = resolved.graph
    if graph is None:
        return {}
    paths = precomputed or network_topology(resolved)
    if paths is None:  # no entry point: nothing to precompute
        return cascade_scores_by_rerun(resolved, hazard, upgrades)

    upgrade_set: Set[str] = set(upgrades) if upgrades else set()
    protected = {name for name, up in resolved.drain_upgrades.items() if up and up in upgrade_set}
    context = _dry_context(resolved, upgrade_set, protected)
    _run_steps(resolved, _dry_hazard(hazard), context)

    lost_now: Set[Any] = set(context["lost_facilities"])
    facilities = _layer_nodes(graph, config.LAYER_CRITICAL_SERVICE)
    weight = {node: facility_priority(graph, node) for node in facilities}

    def total(lost: Set[Any]) -> float:
        return float(sum(weight[node] for node in sorted(lost, key=str)))

    baseline = total(lost_now)
    # a facility is reached only if both it and its access road are
    needs: Dict[Any, List[Any]] = {}
    powered_by: Dict[Any, List[Any]] = {}
    for node in facilities:
        center = _center_of(graph, node, resolved)
        for target in {node, center} - {None}:
            needs.setdefault(target, []).append(node)
        power_name = _facility_power(graph, node, resolved)
        if power_name is not None:
            powered_by.setdefault(power_name, []).append(node)

    roads_of: Dict[Any, List[Any]] = {}
    for road, drain_name in (resolved.road_drain_links or {}).items():
        roads_of.setdefault(drain_name, []).append(road)

    def lost_to(cut: Iterable[Any]) -> Set[Any]:
        return {node for target in cut for node in needs.get(target, ())}

    scores: Dict[str, float] = {}
    for node, data in sorted(graph.nodes(data=True), key=lambda item: str(item[0])):
        layer = data.get(config.LAYER_ATTRIBUTE)
        extra: Set[Any] = set()
        if layer == config.LAYER_ROAD:
            extra = lost_to(paths.cut_off_by(node))
        elif layer == config.LAYER_POWER:
            if not _is_upgraded_power(graph, resolved, node, upgrade_set):
                extra = set(powered_by.get(node, ()))
        elif layer == config.LAYER_DRAINAGE:
            roads = [] if node in protected else roads_of.get(node, [])
            if len(roads) == 1:
                extra = lost_to(paths.cut_off_by(roads[0]))
            elif roads:
                extra = lost_to(paths.reachable - paths.reachable_without(roads))
        else:
            continue
        added = extra - lost_now
        loss = total(lost_now | added) if added else baseline
        scores[str(node)] = round(max(loss - baseline, 0.0), 9)
    return scores


def _dry_hazard(hazard: Hazard) -> Hazard:
    # scoring is hazard-independent: no rain, no storm
    return Hazard(rain_depth_mm=0.0, duration_hours=hazard.duration_hours,
                  runoff_coefficient=hazard.runoff_coefficient)


def _dry_context(resolved: Network, upgrade_set: Set[str], protected: Set[str],
                 failed_drains: Sequence[str] = (), failed_power: Sequence[str] = (),
                 failed_roads: Sequence[str] = ()) -> Dict[str, Any]:
    graph = resolved.graph
    return {
        "upgrades": upgrade_set,
        "protected_drains": protected,
        "failed_drains": set(failed_drains) & set(resolved.drains) - protected,
        "failed_power": set(failed_power),
        "failed_roads": set(failed_roads),
        "area_overrides": None,
        "graph": graph,
        "entry_node": resolved.entry_node or (_default_entry(graph) if graph is not None else None),
    }


def cascade_scores_by_rerun(network: Any, hazard: Hazard,
                            upgrades: Optional[Iterable[str]] = None) -> Dict[str, float]:
    """Cascade score of every asset = service loss when that asset alone fails.

    The score is a property of the network alone: the storm is switched off, so
    the only water in play is the intrinsic runoff of a dry catchment.  A failed
    drain blocks the roads linked to it, a failed road is impassable, and a
    failed power node stops whatever depends on it.

    Read-only: each scenario is evaluated on a fresh adapter, so neither the
    caller's graph nor the module state is modified.
    """
    resolved = _resolve_network(network)
    graph = resolved.graph
    upgrade_set: Set[str] = set(upgrades) if upgrades else set()
    protected = {
        name for name, up in resolved.drain_upgrades.items() if up and up in upgrade_set
    }
    dry = _dry_hazard(hazard)

    def _run(
        failed_drains: Sequence[str],
        failed_power: Sequence[str],
        failed_roads: Sequence[str] = (),
    ) -> float:
        context = _dry_context(resolved, upgrade_set, protected,
                               failed_drains, failed_power, failed_roads)
        _run_steps(resolved, dry, context)
        return float(_step_t3(resolved, dry, context)["service_loss"])

    baseline = _run((), ())

    assets: List[tuple] = []
    if graph is not None:
        for node, data in sorted(graph.nodes(data=True), key=lambda item: str(item[0])):
            layer = data.get(config.LAYER_ATTRIBUTE)
            if layer == config.LAYER_DRAINAGE:
                assets.append(("drain", node))
            elif layer == config.LAYER_POWER:
                assets.append(("power", node))
            elif layer == config.LAYER_ROAD:
                assets.append(("road", node))

    scores: Dict[str, float] = {}
    for kind, name in assets:
        if kind == "drain":
            loss = _run([name], ())
        elif kind == "power":
            loss = _run((), [name])
        else:  # road
            loss = _run((), (), [name])
        scores[str(name)] = round(max(loss - baseline, 0.0), 9)
    return scores
