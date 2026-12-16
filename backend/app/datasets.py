"""Networks the API can simulate.

The first and default one is the corridor from ``geospatial/``. The older
``synthetic_corridor_01`` and the engine's ``engine_fixture_*`` test networks stay
available. All datasets here are synthetic.
"""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass, field
from typing import Callable, Dict, Tuple

import networkx as nx

from . import corridor
from .engine import ENGINE_ROOT, cascade_engine, config

sys.path.insert(0, str(ENGINE_ROOT.parent))

from geospatial import loader  # noqa: E402

SYNTHETIC = "SYNTHETIC_ASSET"
ASSUMED = "USER_ASSUMPTION"


@dataclass(frozen=True)
class Dataset:
    area_id: str
    label: str
    description: str
    version: str
    build_graph: Callable[[], nx.Graph]
    #: id -> (kind, label, x, y); x/y are schematic drawing positions
    layout: Dict[str, Tuple[str, str, int, int]]
    #: (upgrade id, target node, label, illustrative cost in rupees)
    upgrades: Tuple[Tuple[str, str, str, int], ...] = ()
    default_rain_mm: float = 25
    default_budget_inr: float = 0
    provenance: str = SYNTHETIC
    #: id -> short label drawn inside the node
    codes: Dict[str, str] = field(default_factory=dict)

    def label_of(self, asset_id: str) -> str:
        entry = self.layout.get(asset_id)
        return entry[1] if entry else asset_id

    def network_block(self) -> dict:
        """Describe the graph in the response contract's shape."""
        graph = self.build_graph()
        missing = set(graph.nodes) - set(self.layout)
        if missing:
            raise ValueError(f"{self.area_id}: no drawing position for {sorted(missing)}")

        assets = [
            {"asset_id": asset_id, "kind": kind, "label": label, "x": x, "y": y,
             "code": self.codes.get(asset_id, "" if kind == "entry" else asset_id),
             "lat": graph.nodes[asset_id].get("lat"), "lon": graph.nodes[asset_id].get("lon"),
             "provenance": self.provenance, "attributes": _attributes(graph, asset_id, kind)}
            for asset_id, (kind, label, x, y) in self.layout.items()
        ]

        links = {}

        def link(source, target, kind):
            links.setdefault((frozenset((source, target)), kind),
                             {"from": source, "to": target, "kind": kind, "provenance": self.provenance})

        kinds = {asset_id: entry[0] for asset_id, entry in self.layout.items()}
        for a, b, data in graph.edges(data=True):
            dependency = data.get("link")
            if dependency == "drain":
                drain, road = (a, b) if kinds[a] == "drain" else (b, a)
                link(drain, road, "road_drain")
            elif dependency == "power":
                source, dependent = (a, b) if kinds[a] == "power" else (b, a)
                link(source, dependent, "power")
            elif dependency is None:
                road_like = {"road", "entry"}
                link(a, b, "road" if kinds[a] in road_like and kinds[b] in road_like else "access")
        for node, data in graph.nodes(data=True):
            if data.get("downstream"):
                link(node, data["downstream"], "drain_flow")
        return {"layout": "SCHEMATIC", "assets": assets, "links": list(links.values())}


def _attributes(graph, node, kind) -> list:
    data = graph.nodes[node]
    fields = {
        "drain": [("capacity_m3s", "capacity", "m3/s"), ("storage_m3", "storage", "m3"),
                  ("area_ha", "catchment area", "ha")],
        "power": [("capacity_mw", "capacity", "MW"), ("load_mw", "load", "MW")],
    }.get(kind, [])
    labels = graph.graph.get("provenance", {}).get(node, {})
    found = [{"name": name, "value": data[key], "unit": unit, "provenance": labels.get(key, ASSUMED)}
             for key, name, unit in fields if key in data]
    if kind == "facility":
        found.append({"name": "priority weight", "value": cascade_engine.facility_priority(graph, node),
                      "unit": None, "provenance": labels.get("priority_weight", ASSUMED)})
    return found


def _load_engine_fixtures():
    """Load simulation-engine/tests/network_fixture.py by path, without modifying it."""
    path = ENGINE_ROOT / "tests" / "network_fixture.py"
    spec = importlib.util.spec_from_file_location("engine_network_fixture", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_fixtures = _load_engine_fixtures()

_FIXTURE_LAYOUT = {
    "R1": ("road", "Road 1", 120, 210),
    "R2": ("road", "Road 2", 330, 210),
    "R4": ("road", "Road 4", 540, 210),
    "R3": ("road", "Road 3", 330, 110),
    "hospital": ("facility", "Hospital", 750, 210),
    "clinic": ("facility", "Clinic", 540, 80),
    "D1": ("drain", "Drain 1 (pumped head)", 120, 330),
    "D2": ("drain", "Drain 2", 330, 330),
    "D3": ("drain", "Drain 3 (outlet)", 540, 330),
    "P1": ("power", "Substation", 120, 80),
}


def _fixture(area_id, label, description, build_graph) -> Dataset:
    return Dataset(area_id, label, description, "engine-network-fixture",
                   build_graph, _FIXTURE_LAYOUT)


def _koramangala() -> Dataset:
    """The geospatial corridor, drawn with the road spine running left to right."""
    spine = [("rd_entry_north", "Entry road (north)"), ("rd_sona", "Road at Sona junction"),
             ("rd_forum", "Road at Forum Mall"), ("rd_5th_block", "Road at 5th Block"),
             ("rd_80ft_4thblk", "80 Feet Road, 4th Block"), ("rd_stp", "Road at STP")]
    drains = [("dr_koramangala_head", "Head drain"), ("dr_sona_jn", "Sona junction drain"),
              ("dr_forum_mall", "Forum Mall drain (pumped)"), ("dr_5th_block", "5th Block drain"),
              ("dr_80ft_4thblk", "80 Feet Road drain"), ("dr_stp_inlet", "STP inlet drain"),
              ("dr_outlet", "Outlet drain")]
    # spur road, its facility, and the spine position it branches from
    spurs = [("rd_water_spur", "Water station access", "f_water_station", "Water station", 1),
             ("rd_hospital_spur", "Hospital access", "f_hospital", "Hospital", 2),
             ("rd_clinic_spur", "Clinic access", "f_clinic", "Clinic", 3),
             ("rd_school_spur", "School access", "f_school", "School", 4),
             ("rd_shelter_spur", "Shelter access", "f_shelter", "Shelter", 5)]
    layout, codes = {}, {}

    def place(asset_id, kind, label, x, y, code):
        layout[asset_id] = (kind, label, x, y)
        codes[asset_id] = code

    for i, (asset_id, label) in enumerate(spine):
        place(asset_id, "road", label, 90 + 140 * i, 230, f"R{i + 1}")
    for i, (asset_id, label) in enumerate(drains):
        place(asset_id, "drain", label, 90 + 140 * i, 360, f"D{i + 1}")
    for road, road_label, facility, facility_label, i in spurs:
        place(road, "road", road_label, 90 + 140 * i, 140, f"S{i}")
        place(facility, "facility", facility_label, 90 + 140 * i, 50, facility_label.split()[0])
    place("pw_koramangala_sub", "power", "Koramangala substation", 370, 470, "P1")
    place("pw_stp_sub", "power", "STP substation", 650, 470, "P2")

    upgrades = tuple(
        (item["id"], item["node"], item["description"].rstrip("."), item["cost_inr"])
        for item in loader.load_upgrades()["upgrades"]
    )
    return Dataset(
        "koramangala_80ft_synthetic", "80 Feet Road, Koramangala (synthetic)",
        "A real road name on an entirely synthetic network: no surveyed assets or capacities.",
        "koramangala-80ft-synthetic-0.2", loader.load_corridor, layout, upgrades,
        default_rain_mm=20, default_budget_inr=6_000_000, codes=codes,
    )


DATASETS: Dict[str, Dataset] = {
    dataset.area_id: dataset
    for dataset in (
        _koramangala(),
        Dataset(
            corridor.AREA_ID, "Demo corridor (synthetic)",
            "Invented corridor with illustrative upgrade options.",
            corridor.DATASET_VERSION, corridor.build_graph,
            {asset_id: (kind, label, x, y) for asset_id, kind, label, x, y in corridor.ASSETS},
            tuple(corridor.UPGRADES), default_rain_mm=60, default_budget_inr=3_000_000,
        ),
        _fixture("engine_fixture_base", "Engine test network: base",
                 "The engine's six-node test network. No upgrade options.", _fixtures.base_graph),
        _fixture("engine_fixture_blocked_outlet", "Engine test network: blocked outlet",
                 "Test variant with no drain storage and a throttled outlet.",
                 _fixtures.graph_with_empty_roads),
        _fixture("engine_fixture_power_failure", "Engine test network: power failure",
                 "Test variant whose substation has no capacity.", _fixtures.graph_with_power_failure),
    )
}
