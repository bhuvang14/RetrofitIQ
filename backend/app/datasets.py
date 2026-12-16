"""Networks the API can simulate.

This registry is the seam for the geospatial loader: no loader or interface for
one exists yet. To add the real dataset, register a ``Dataset`` whose
``build_graph`` returns the loaded NetworkX graph.

The ``engine_fixture_*`` networks are the simulation engine's own test networks,
imported unchanged. All datasets here are synthetic.
"""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from typing import Callable, Dict, Tuple

import networkx as nx

from . import corridor
from .engine import ENGINE_ROOT, cascade_engine, config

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

    def network_block(self) -> dict:
        """Describe the graph in the response contract's shape."""
        graph = self.build_graph()
        missing = set(graph.nodes) - set(self.layout)
        if missing:
            raise ValueError(f"{self.area_id}: no drawing position for {sorted(missing)}")

        assets = [
            {"asset_id": asset_id, "kind": kind, "label": label, "x": x, "y": y,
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
    found = [{"name": name, "value": data[key], "unit": unit, "provenance": ASSUMED}
             for key, name, unit in fields if key in data]
    if kind == "facility":
        found.append({"name": "priority weight", "value": cascade_engine.facility_priority(graph, node),
                      "unit": None, "provenance": ASSUMED})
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


DATASETS: Dict[str, Dataset] = {
    dataset.area_id: dataset
    for dataset in (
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
