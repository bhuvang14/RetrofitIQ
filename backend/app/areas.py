"""Dashboard datasets made on demand from a drain on the City map.

Nothing is registered or stored: the area id names the drain, so the same id
always gives the same dataset from the same city store.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict

import networkx as nx

from .datasets import ASSUMED, CostRange, Dataset, _schematic, loader
from .engine import cascade_engine, config, hazard_model

from geospatial import area as area_builder  # noqa: E402
from geospatial import city_store  # noqa: E402

PREFIX = "area_"
AREA_ID = re.compile(r"area_(dr_c\d{3}_\d+)")
VERSION = "area-1"
DEFAULT_RAIN_MM = 30
MAX_DRAIN_UPGRADES = 6
MAX_POWER_UPGRADES = 2
NATURE_MEASURES = 3
BUDGET_SHARE = 0.4  # of the whole catalogue, so there is a choice to make
#: rupees per km of enlarged drain: low, base, high (see docs/data-sources.md)
DRAIN_RATE = (3.9e7, 10.7e7, 11.3e7)
SUBSTATION_COST = (1_600_000, 3_200_000, 6_400_000)
_CORRIDOR_UPGRADES = Path(loader.GEOSPATIAL_DIR) / "upgrades_real.json"
_KINDS = {"road": "road", "drainage": "drain", "critical_service": "facility", "power": "power"}


class UnknownArea(KeyError):
    pass


@lru_cache(maxsize=16)
def _built(drain_id: str) -> Dict[str, Any]:
    db = city_store.open_store()
    try:
        built = area_builder.build(db, drain_id)
        built["store_version"] = city_store.version(db)
    except area_builder.UnknownArea as exc:
        raise UnknownArea(exc.args[0]) from exc
    finally:
        db.close()
    loader.validate(built["payload"])
    return built


def _graph(payload) -> nx.Graph:
    graph = nx.Graph()
    labels = {}
    for node in payload["nodes"]:
        graph.add_node(node["id"], layer=node["layer"], **node["attributes"])
        labels[node["id"]] = node["provenance"]
    for edge in payload["edges"]:
        graph.add_edge(edge["source"], edge["target"], **edge["attributes"])
    graph.graph["provenance"] = labels
    return graph


def _round(rupees: float) -> int:
    return int(round(rupees, -5))


def _in_sentence(name: str) -> str:
    return name[0].lower() + name[1:]  # "stormwater drain D3", keeping the code's capital


def _catalogue(graph: nx.Graph, names: Dict[str, str]) -> list:
    """Upgrade options: enlarge drains, harden substations, and nature-based measures."""
    network = hazard_model.network_from_graph(graph)
    overflow = cascade_engine.evaluate(
        network, hazard_model.Hazard(rain_depth_mm=DEFAULT_RAIN_MM)).drain_overflow_m3
    # only a drain beside a road can cut a facility off, so those are offered first
    beside_road = {d["drain"] for _n, d in graph.nodes(data=True) if d.get("drain")}
    drains = sorted((n for n, d in graph.nodes(data=True) if d["layer"] == config.LAYER_DRAINAGE),
                    key=lambda n: (not (overflow.get(n) and n in beside_road),
                                   -overflow.get(n, 0.0), -graph.nodes[n]["area_ha"], n))
    items = []
    for drain in drains[:MAX_DRAIN_UPGRADES]:
        length = graph.nodes[drain]["length_m"]
        low, base, high = (_round(rate * length / 1000) or 100_000 for rate in DRAIN_RATE)
        items.append({
            "id": f"UPG-{drain}", "node": drain, "type": "drain",
            "description": f"Enlarge {_in_sentence(names[drain])}",
            "cost_low_inr": low, "cost_base_inr": base, "cost_high_inr": high,
            "cost_provenance": "ESTIMATED_ATTRIBUTE",
            "cost_basis": f"{length:.0f} m of drain at Rs 10.7 crore per km (range 3.9 to 11.3), from "
                          "published Bengaluru drain figures. Not a quote.",
        })
    substations = sorted((n for n, d in graph.nodes(data=True) if d["layer"] == config.LAYER_POWER),
                         key=lambda n: (-graph.degree(n), n))
    for station in substations[:MAX_POWER_UPGRADES]:
        low, base, high = SUBSTATION_COST
        items.append({
            "id": f"UPG-{station}", "node": station, "type": "power",
            "description": f"Harden {_in_sentence(names[station])}",
            "cost_low_inr": low, "cost_base_inr": base, "cost_high_inr": high,
            "cost_provenance": ASSUMED,
            "cost_basis": "Assumed, with a range of half to double. No source was verified.",
        })
    # the same assumed measures and effects as the corridor's, placed on the worst drains here
    measures = [u for u in json.loads(_CORRIDOR_UPGRADES.read_text(encoding="utf-8"))["upgrades"]
                if u["type"] in loader.NATURE_TYPES][:NATURE_MEASURES]
    for measure, drain in zip(measures, drains):
        text = measure["type"].replace("_", " ").capitalize()
        items.append({**measure, "id": f"NBS-{drain}", "node": drain,
                      "description": f"{text} at {_in_sentence(names[drain])}"})
    return items


@lru_cache(maxsize=16)
def dataset(area_id: str) -> Dataset:
    match = AREA_ID.fullmatch(area_id)
    if not match:
        raise UnknownArea(f"{area_id} is not an area id.")
    drain_id = match.group(1)
    built = _built(drain_id)
    graph = _graph(built["payload"])

    positions = _schematic(graph, gap=(96, 56))
    layout, codes, counts, names = {}, {}, {}, {}
    for node, data in graph.nodes(data=True):
        kind = "entry" if node == city_store.GATEWAY else _KINDS[data["layer"]]
        counts[kind] = counts.get(kind, 0) + 1
        code = {"road": "R", "drain": "D", "power": "P", "facility": "F", "entry": ""}[kind]
        code += str(counts[kind]) if code else ""
        if kind == "facility":
            label, code = data["name"], data["service_type"].title()
        elif kind == "road":
            label = f"{data['name']} ({code})"
        elif kind == "entry":
            label = "Roads into the area"
        else:
            label = f"Stormwater drain {code}" if kind == "drain" else f"Substation {code}"
        names[node] = label
        layout[node] = (kind, label, *positions[node])
        codes[node] = code

    items = _catalogue(graph, names)
    nature = {item["id"]: item for item in items if item["type"] in loader.NATURE_TYPES}
    total = sum(item["cost_base_inr"] for item in items)
    budget = max(round(total * BUDGET_SHARE, -6), min(item["cost_base_inr"] for item in items))

    def build_graph():
        graph = _graph(built["payload"])
        for item in items:  # the engine applies an upgrade to the node that names it
            if item["type"] not in loader.NATURE_TYPES:
                graph.nodes[item["node"]]["upgrade"] = item["id"]
        return loader.attach_measures(graph, {"upgrades": items})

    return Dataset(
        area_id, f"Around {built['road_name']} ({drain_id})",
        "A neighbourhood cut from the city map around one drain. Locations come from OpenStreetMap "
        "(ODbL) and OpenCity drain layers; capacities, flow direction and power links are assumed.",
        f"{built['store_version']}-{drain_id}-{VERSION}", build_graph, layout,
        tuple((item["id"], item["node"], item["description"], item["cost_base_inr"]) for item in items),
        default_rain_mm=DEFAULT_RAIN_MM, default_budget_inr=int(budget), codes=codes,
        cost_ranges={item["id"]: CostRange(item["cost_low_inr"], item["cost_high_inr"],
                                           item["cost_provenance"], item["cost_basis"])
                     for item in items},
        nature=nature, provenance="REAL_SOURCE_GEOMETRY",
        link_provenance={"road_drain": ASSUMED, "drain_flow": ASSUMED, "power": ASSUMED,
                         "access": ASSUMED},
        limitations=(
            "This area is cut automatically from the city map and has not been checked by a person.",
            "Drain capacities and flow directions are assumed by a design rule, so which drains "
            "overflow says little about which drains really do.",
            "Water from upstream drains left out is added to the drain it would enter.",
            "Road points between junctions are merged, only one route to each facility is modelled, "
            "and only main roads are included.",
            "Which facilities and drains each substation and road serves is assumed.",
            "Costs are screening estimates, not quotes; upgrade options are generated by rule.",
            "The model has not been validated against observations.",
            "Outputs are not calibrated flood depths, surveyed municipal data, verified costs or "
            "live warnings.",
        ),
        notes={
            "network": "Locations and road connectivity come from mapped sources; how assets "
                       "affect each other is assumed.",
            "power": "Which assets the substation serves is assumed.",
            "access": "Each facility is assumed to be reached from one mapped road point.",
            "road": "Road connectivity is mapped; only one route per facility is kept.",
            "costs": "Upgrade costs are estimates, not quotes: drains use Rs 10.7 crore per km "
                     "(range 3.9 to 11.3) from published Bengaluru figures, and substation costs are "
                     "assumed.",
            "nature": "Nature-based measures cut a set share of one catchment's runoff or add "
                      "storage there. The effects and their costs are assumed, and site space is "
                      "not checked.",
        },
    )


@lru_cache(maxsize=4)
def scene(area_id: str) -> Dict[str, Any]:
    match = AREA_ID.fullmatch(area_id)
    if not match:
        raise UnknownArea(f"{area_id} is not an area id.")
    return area_builder.scene(_built(match.group(1)))
