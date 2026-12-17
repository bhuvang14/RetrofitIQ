"""Describe an engine result for people: dependencies, events, access, recovery.

No hydrology here. Every state and volume comes from the engine.
"""

from __future__ import annotations

import math

import networkx as nx

from .datasets import ASSUMED, SYNTHETIC
from .engine import cascade_engine, config, hazard_model

MODELLED = "MODELLED_OUTPUT"


def finite(value):
    return round(value, 3) if value is not None and math.isfinite(value) else None


def network_of(context):
    return hazard_model.network_from_graph(context.graph)


def drainage(result) -> dict:
    step = result.cascade.steps["t1_direct_stress"]
    return {
        "runoff_volume_m3": finite(step["runoff_volume_m3"]),
        "peak_flow_m3s": finite(step["peak_flow_m3s"]),
        "discharged_m3": finite(step["discharged_m3"]),
        "stored_m3": finite(step["total_stored_m3"]),
        "overflow_m3": finite(step["total_overflow_m3"]),
        "mass_balance_residual_m3": finite(step["mass_balance_residual_m3"]),
        "drains": [
            {"asset_id": name, "inflow_m3": finite(d["inflow_m3"]), "passed_m3": finite(d["passed_m3"]),
             "stored_m3": finite(d["stored_m3"]), "overflow_m3": finite(d["overflow_m3"]),
             "capacity_m3s": finite(d["capacity_m3s"]), "utilisation": finite(d["utilisation"])}
            for name, d in step["drains"].items()
        ],
    }


def dependencies(context, network) -> list:
    """Every directed dependency in the dataset, triggered or not."""
    graph, limit = context.graph, context.thresholds
    found = []

    def add(source, destination, kind, trigger, effect, assumption, provenance=SYNTHETIC):
        found.append({"source": source, "destination": destination, "type": kind, "trigger": trigger,
                      "effect": effect, "provenance": provenance, "assumption": assumption})

    for name, drain in network.drains.items():
        if drain.downstream:
            add(name, drain.downstream, "drain_flow", "water passed downstream",
                "adds inflow to the next drain", "Flow direction is assumed, not surveyed.", ASSUMED)
    for road, drain in network.road_drain_links.items():
        # the engine also files a facility's own drain link here, the wrong way round
        if graph.nodes[road].get("layer") != config.LAYER_ROAD:
            continue
        add(drain, road, "road_drain", f"overflow of at least {limit['road_overflow_m3']:g} m3",
            "road blocked (proxy)", "Road blocking is a proxy rule, not a flood depth.", ASSUMED)
    for power, dependents in network.pump_power_links.items():
        for dependent in dict.fromkeys(dependents):
            add(power, dependent, "power", "substation fails",
                "pump stops" if dependent in network.drains else "facility unpowered",
                context.dataset.notes.get("power", "The power layout is synthetic."))
    for facility, road in network.facility_access.items():
        add(road, facility, "access", "no unblocked road path from the entry",
            "facility unreachable", context.dataset.notes.get(
            "access", "Each facility has one synthetic access road."))
    for source, target, data in graph.edges(data=True):
        kinds = {graph.nodes[source].get("layer"), graph.nodes[target].get("layer")}
        if not data.get("link") and kinds == {"road"}:
            add(source, target, "road", "either segment blocked", "no passage beyond",
                context.dataset.notes.get("road", "The road layout is synthetic."))
    for node, data in graph.nodes(data=True):
        if data.get(config.HEAT_SENSITIVE_ATTRIBUTE):
            add("heat", node, "heat", f"temperature of {limit['heat_stress_c']:g} degC or more",
                f"capacity derated; fails at {limit['heat_failure_c']:g} degC",
                "Heat thresholds are assumptions.", ASSUMED)
        for attribute, effect in ((config.TREE_EXPOSED_ATTRIBUTE, "road obstructed by a fallen tree"),
                                  (config.OVERHEAD_LINE_ATTRIBUTE, "power lost (overhead line down)"),
                                  (config.DEBRIS_EXPOSED_ATTRIBUTE, "drain capacity reduced by debris")):
            if data.get(attribute):
                add("wind", node, "wind", f"gust above {limit['wind_gust_limit_kmh']:g} km/h",
                    effect, "Exposure and the gust limit are assumptions.", ASSUMED)
    return found


def events(context, network, result, links) -> list:
    """The dependencies that actually fired in this run, in step order."""
    cascade, wind = result.cascade, result.wind
    by_key = {(d["source"], d["destination"], d["type"]): d for d in links}
    found = []

    def fire(step, source, destination, kind, effect=None):
        link = by_key.get((source, destination, kind))
        if link:
            found.append({**link, "step": step, "effect": effect or link["effect"],
                          "provenance": MODELLED})

    for name, state in cascade.heat_states.items():
        if state != "normal":
            fire("t1_direct_stress", "heat", name, "heat",
                 "substation failed" if state == "failed" else "substation stressed by heat")
    for name in (*wind.obstructed_roads, *wind.downed_power, *wind.debris_drains):
        fire("t1_direct_stress", "wind", name, "wind")
    for name, drain in network.drains.items():
        if drain.downstream and cascade.drain_overflow_m3.get(name):
            fire("t1_direct_stress", name, drain.downstream, "drain_flow",
                 "upstream drain is over capacity")
    for road, drain in network.road_drain_links.items():
        if road in cascade.blocked_roads and (
                cascade.drain_overflow_m3.get(drain, 0) >= context.thresholds["road_overflow_m3"]):
            fire("t2_cascade", drain, road, "road_drain")
    for power in sorted(cascade.failed_power_nodes):
        for dependent in dict.fromkeys(network.pump_power_links.get(power, [])):
            if dependent in cascade.stopped_pumps or dependent in cascade.unpowered_facilities:
                fire("t2_cascade", power, dependent, "power")
    for facility in sorted(cascade.unreachable_facilities):
        fire("t2_cascade", network.facility_access.get(facility), facility, "access")
    return found


def _route(context, network, blocked):
    """Illustrative path from the corridor entry to the hospital over open roads."""
    graph = context.graph
    hospital = next((n for n, d in graph.nodes(data=True) if d.get("service_type") == "hospital"), None)
    # a dataset that marks no entry road is entered where the engine enters it
    entry = network.entry_node or cascade_engine._default_entry(graph)
    if hospital is None or entry is None:
        return None
    roads = nx.Graph((a, b) for a, b, d in graph.edges(data=True) if not d.get("link"))
    try:
        usual = nx.shortest_path(roads, entry, hospital)
    except nx.NetworkXException:
        return None
    open_roads = roads.subgraph(n for n in roads if n not in blocked)
    try:
        path = nx.shortest_path(open_roads, entry, hospital)
    except nx.NetworkXException:
        path = None
    return {"from": entry, "to": hospital, "usual_path": usual, "path": path,
            "blocked_on_usual_route": [n for n in usual if n in blocked], "provenance": MODELLED}


def accessibility(context, network, result) -> dict:
    cascade, dataset = result.cascade, context.dataset
    facilities = [
        {"asset_id": node, "label": dataset.label_of(node),
         "priority_weight": cascade_engine.facility_priority(context.graph, node),
         "road_access": node not in cascade.unreachable_facilities,
         "powered": node not in cascade.unpowered_facilities,
         "within_capacity": node not in cascade.over_capacity_facilities,
         "lost": node in cascade.lost_facilities}
        for node, data in context.graph.nodes(data=True) if data.get("layer") == "critical_service"
    ]
    return {"facilities": facilities, "blocked_roads": sorted(cascade.blocked_roads),
            "ambulance_route": _route(context, network, cascade.blocked_roads)}


def recovery(context, result) -> dict:
    """Assumed repair or clearing time of every affected physical asset."""
    cascade = result.cascade
    factor = result.air_quality["repair_time_factor"] if result.air_quality else 1.0
    affected = [("drain", n) for n, v in cascade.drain_overflow_m3.items() if v > 0]
    affected += [("road", n) for n in sorted(cascade.blocked_roads)]
    affected += [("power", n) for n in sorted(cascade.failed_power_nodes)]
    items = [{"asset_id": name, "kind": kind,
              "hours": round(context.repair_hours[kind] * factor, 2), "provenance": ASSUMED}
             for kind, name in affected]
    return {"items": items, "time_factor": factor,
            "crew_hours": round(sum(i["hours"] for i in items), 2),
            "longest_hours": max((i["hours"] for i in items), default=0)}


def choke_points(context) -> list:
    """Assets ranked by the service loss when each one alone fails."""
    scores = cascade_engine.cascade_scores(context.graph, context.scenario.rain)
    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    return [{"asset_id": name, "label": context.dataset.label_of(name), "score": score,
             "provenance": MODELLED} for name, score in ranked]
