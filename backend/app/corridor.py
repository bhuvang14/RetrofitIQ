"""The synthetic demo corridor. None of it is surveyed data.

Replace this module with the geospatial dataset when one exists.
"""

from __future__ import annotations

import networkx as nx

from .engine import config

AREA_ID = "synthetic_corridor_01"
DATASET_VERSION = "synthetic-corridor-0.1"

SYNTHETIC = "SYNTHETIC_ASSET"
ASSUMED = "USER_ASSUMPTION"

# id, kind, label, x, y (schematic drawing positions)
ASSETS = [
    ("entry", "entry", "Corridor entry", 60, 210),
    ("R1", "road", "Road segment 1", 200, 210),
    ("R2", "road", "Road segment 2", 360, 210),
    ("R3", "road", "Road segment 3", 520, 210),
    ("R4", "road", "Road segment 4", 680, 210),
    ("clinic", "facility", "Clinic", 360, 90),
    ("school", "facility", "School", 520, 90),
    ("hospital", "facility", "Hospital", 820, 210),
    ("D1", "drain", "Drain 1 (head)", 680, 330),
    ("D2", "drain", "Drain 2", 520, 330),
    ("D3", "drain", "Drain 3 (pumped outlet)", 280, 330),
    ("SS1", "power", "Substation", 200, 90),
]

# drain: (capacity m3/s, storage m3, own catchment ha, upstream, downstream)
DRAINS = {
    "D1": (0.25, 100.0, 3.0, None, "D2"),
    "D2": (0.40, 100.0, 2.0, "D1", "D3"),
    "D3": (0.40, 100.0, 1.0, "D2", None),
}
ROAD_DRAIN = {"R1": "D3", "R2": "D3", "R3": "D2", "R4": "D1"}
FACILITY_ROAD = {"clinic": "R2", "school": "R3", "hospital": "R4"}
POWERED = ["D3", "clinic", "school", "hospital"]

# upgrade id, target drain, label, illustrative cost in rupees
UPGRADES = [
    ("upgrade_D1", "D1", "Enlarge Drain 1", 2_000_000),
    ("upgrade_D2", "D2", "Enlarge Drain 2", 2_500_000),
]

CATCHMENT_HA = sum(drain[2] for drain in DRAINS.values())


def build_graph() -> nx.Graph:
    graph = nx.Graph()
    graph.add_node("entry", layer="road")
    for road, drain in ROAD_DRAIN.items():
        graph.add_node(road, layer="road", drain=drain)
    for upgrade_id, target, _label, _cost in UPGRADES:
        graph.add_node(target, upgrade=upgrade_id)
    for name, (capacity, storage, area, upstream, downstream) in DRAINS.items():
        graph.add_node(name, layer="drainage", capacity_m3s=capacity, storage_m3=storage,
                       area_ha=area, upstream=upstream, downstream=downstream)
    graph.nodes["D3"]["node_type"] = config.PUMP_NODE_TYPE
    graph.add_node("SS1", layer="power", capacity_mw=5.0, load_mw=3.0)
    for name, road in FACILITY_ROAD.items():
        graph.add_node(name, layer="critical_service", service_type=name, road=road)

    nx.add_path(graph, ["entry", "R1", "R2", "R3", "R4"])
    for name, road in FACILITY_ROAD.items():
        graph.add_edge(road, name)
    # "link" keeps dependency edges out of the road reachability walk
    for road, drain in ROAD_DRAIN.items():
        graph.add_edge(road, drain, link="drain")
    nx.add_path(graph, ["D1", "D2", "D3"], link="flow")
    for dependent in POWERED:
        graph.add_edge("SS1", dependent, link="power")
    return graph


def _attribute(name, value, unit):
    return {"name": name, "value": value, "unit": unit, "provenance": ASSUMED}


def network_block() -> dict:
    assets = []
    for asset_id, kind, label, x, y in ASSETS:
        attributes = []
        if asset_id in DRAINS:
            capacity, storage, area, _up, _down = DRAINS[asset_id]
            attributes = [
                _attribute("capacity", capacity, "m3/s"),
                _attribute("storage", storage, "m3"),
                _attribute("catchment area", area, "ha"),
            ]
        elif kind == "facility":
            attributes = [_attribute("priority weight", config.DEFAULT_PRIORITY_WEIGHTS[asset_id], None)]
        assets.append({"asset_id": asset_id, "kind": kind, "label": label, "x": x, "y": y,
                       "provenance": SYNTHETIC, "attributes": attributes})

    roads = ["entry", "R1", "R2", "R3", "R4"]
    pairs = [(a, b, "road") for a, b in zip(roads, roads[1:])]
    pairs += [(road, name, "access") for name, road in FACILITY_ROAD.items()]
    pairs += [("D1", "D2", "drain_flow"), ("D2", "D3", "drain_flow")]
    pairs += [(drain, road, "road_drain") for road, drain in ROAD_DRAIN.items()]
    pairs += [("SS1", dependent, "power") for dependent in POWERED]
    links = [{"from": a, "to": b, "kind": kind, "provenance": SYNTHETIC} for a, b, kind in pairs]
    return {"layout": "SCHEMATIC", "assets": assets, "links": links}
