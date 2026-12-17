"""Networks the API can simulate.

The interface offers only ``koramangala_80ft_real``: locations and road connectivity
come from mapped sources; hydraulic, power and cost values are assumed. The synthetic
networks stay defined, unlisted, as fixtures for the tests.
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


GREY_EFFECTS = {
    "drain": "No capacity limit and no failure (optimistic)",
    "road": "Not blocked by drain overflow (does not clear fallen trees)",
    "power": "Does not fail from heat or wind",
}


def _effect_note(item: dict) -> str:
    reduction, storage = item["runoff_reduction"], item["added_storage_m3"]
    parts = []
    if reduction["high"]:
        parts.append(f"keeps {reduction['base']:.0%} of this catchment's runoff out of the drain "
                     f"(range {reduction['low']:.0%} to {reduction['high']:.0%})")
    if storage["high"]:
        parts.append(f"adds {storage['base']:g} m3 of storage "
                     f"(range {storage['low']:g} to {storage['high']:g})")
    text = " and ".join(parts) or "no modelled effect"
    return f"{text[0].upper()}{text[1:]}. Assumed; site space is not checked."


@dataclass(frozen=True)
class CostRange:
    """Low and high rupee estimates around an upgrade's base cost, and where they come from."""

    low: float
    high: float
    provenance: str
    basis: str


@dataclass(frozen=True)
class Dataset:
    area_id: str
    label: str
    description: str
    version: str
    build_graph: Callable[[], nx.Graph]
    #: id -> (kind, label, x, y); x/y are schematic drawing positions
    layout: Dict[str, Tuple[str, str, int, int]]
    #: (upgrade id, target node, label, base cost estimate in rupees)
    upgrades: Tuple[Tuple[str, str, str, int], ...] = ()
    #: nature-based upgrade id -> its catalogue entry
    nature: Dict[str, dict] = field(default_factory=dict)
    #: upgrade id -> range and basis; missing means a single assumed value
    cost_ranges: Dict[str, CostRange] = field(default_factory=dict)
    default_rain_mm: float = 25
    default_budget_inr: float = 0
    provenance: str = SYNTHETIC
    #: id -> short label drawn inside the node
    codes: Dict[str, str] = field(default_factory=dict)
    #: link kind -> provenance, where it differs from the assets'
    link_provenance: Dict[str, str] = field(default_factory=dict)
    #: offered in the interface; unlisted datasets remain for tests
    listed: bool = False
    #: empty means the default synthetic-data wording
    limitations: Tuple[str, ...] = ()
    #: statements about this dataset's network, replacing the synthetic-network ones
    notes: Dict[str, str] = field(default_factory=dict)

    def set_effects(self, graph: nx.Graph, level: str) -> None:
        """Put the nature-based effects of one level (low, base, high) on the graph."""
        loader.attach_measures(graph, {"upgrades": list(self.nature.values())}, level)

    def option_fields(self, upgrade_id: str, target: str, cost: float) -> dict:
        """The descriptive part of an upgrade option in API responses."""
        item = self.nature.get(upgrade_id)
        if item:
            category, measure = "nature_based", item["type"]
            note = _effect_note(item)
        else:
            category = "grey"
            measure = self.layout.get(target, ("drain",))[0]
            note = GREY_EFFECTS.get(measure, "Hardened")
        return {**self.cost_fields(upgrade_id, cost), "category": category,
                "measure_type": measure, "effect_note": note}

    def cost_fields(self, upgrade_id: str, cost: float) -> dict:
        """The cost block of an upgrade option."""
        found = self.cost_ranges.get(upgrade_id) or CostRange(
            cost, cost, ASSUMED, "Assumed value; no source.")
        return {"cost_inr": cost, "cost_low_inr": found.low, "cost_high_inr": found.high,
                "cost_provenance": found.provenance, "cost_basis": found.basis}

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
                             {"from": source, "to": target, "kind": kind,
                              "provenance": self.link_provenance.get(kind, self.provenance)})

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
        if data.get("people_served"):
            found.append({"name": "people relying on it", "value": data["people_served"],
                          "unit": "people", "provenance": labels.get("people_served", ASSUMED)})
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


def _cost_ranges(items) -> Dict[str, CostRange]:
    return {item["id"]: CostRange(item["cost_low_inr"], item["cost_high_inr"],
                                  item["cost_provenance"], item["cost_basis"])
            for item in items}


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

    items = loader.load_upgrades()["upgrades"]
    upgrades = tuple(
        (item["id"], item["node"], item["description"].rstrip("."), item["cost_base_inr"])
        for item in items
    )
    return Dataset(
        "koramangala_80ft_synthetic", "80 Feet Road, Koramangala (synthetic)",
        "A real road name on an entirely synthetic network: no surveyed assets or capacities.",
        "koramangala-80ft-synthetic-0.2", loader.load_corridor, layout, upgrades,
        default_rain_mm=20, default_budget_inr=6_000_000, codes=codes,
        cost_ranges=_cost_ranges(items),
    )


REAL_FILE = loader.GEOSPATIAL_DIR / "koramangala_80ft_real.json"
REAL_UPGRADES_FILE = loader.GEOSPATIAL_DIR / "upgrades_real.json"
_REAL_KINDS = {"road": "road", "drainage": "drain", "critical_service": "facility", "power": "power"}


def _schematic(graph, width=900, height=420, gap=(76, 48)) -> Dict[str, Tuple[int, int]]:
    """Drawing positions that keep the geography but push overlapping boxes apart."""
    lats = [d["lat"] for _n, d in graph.nodes(data=True)]
    lons = [d["lon"] for _n, d in graph.nodes(data=True)]
    at = {n: [50 + (d["lon"] - min(lons)) / (max(lons) - min(lons)) * width,
              50 + (max(lats) - d["lat"]) / (max(lats) - min(lats)) * height]
          for n, d in graph.nodes(data=True)}
    names = list(at)
    for _round in range(300):
        moved = False
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                dx, dy = at[b][0] - at[a][0], at[b][1] - at[a][1]
                if abs(dx) < gap[0] and abs(dy) < gap[1]:
                    moved = True
                    if gap[0] - abs(dx) < gap[1] - abs(dy):
                        push = (gap[0] - abs(dx)) / 2 + 1
                        push = push if dx >= 0 else -push
                        at[a][0] -= push
                        at[b][0] += push
                    else:
                        push = (gap[1] - abs(dy)) / 2 + 1
                        push = push if dy >= 0 else -push
                        at[a][1] -= push
                        at[b][1] += push
        if not moved:
            break
    left, top = min(x for x, _y in at.values()), min(y for _x, y in at.values())
    return {n: (round(x - left + 45), round(y - top + 35)) for n, (x, y) in at.items()}


def _koramangala_real() -> Dataset:
    """Built by ``geospatial/build_corridor.py`` from OpenStreetMap and drain layers."""
    items = loader.load_upgrades(REAL_UPGRADES_FILE, REAL_FILE)["upgrades"]
    nature = {item["id"]: item for item in items if item["type"] in loader.NATURE_TYPES}

    def build_graph():
        return loader.attach_measures(loader.load_corridor(REAL_FILE), {"upgrades": items})

    graph = build_graph()
    positions = _schematic(graph)
    layout, codes, counts = {}, {}, {}
    for node, data in graph.nodes(data=True):
        kind = _REAL_KINDS[data["layer"]]
        counts[kind] = counts.get(kind, 0) + 1
        code = {"road": "R", "drain": "D", "power": "P", "facility": "F"}[kind] + str(counts[kind])
        if kind == "facility":
            label, code = data["name"], data["service_type"].title()
        elif kind == "road":
            label = f"{data['name']} ({code})"
        else:
            label = f"Stormwater drain {code}" if kind == "drain" else "Substation"
        layout[node] = (kind, label, *positions[node])
        codes[node] = code

    upgrades = tuple(
        (item["id"], item["node"], f"{item['description']} ({layout[item['node']][1]})"
         if item["type"] == "power" else item["description"], item["cost_base_inr"])
        for item in items
    )
    return Dataset(
        "koramangala_80ft_real", "80 Feet Road, Koramangala (mapped locations)",
        "Road, drain, facility and substation locations from OpenStreetMap (ODbL) and OpenCity "
        "drain layers. Capacities, flow direction and power links are assumptions; costs are estimates.",
        "koramangala-80ft-real-0.3", build_graph, layout, upgrades,
        default_rain_mm=20, default_budget_inr=50_000_000, codes=codes, listed=True,
        cost_ranges=_cost_ranges(items), nature=nature,
        provenance="REAL_SOURCE_GEOMETRY",
        link_provenance={"road_drain": ASSUMED, "drain_flow": ASSUMED, "power": ASSUMED,
                         "access": ASSUMED},
        limitations=(
            "Only locations, street names and road connectivity come from mapped sources; they "
            "are not field-verified.",
            "Drain capacities and flow directions are assumed, not surveyed.",
            "Costs are screening estimates, not quotes: drain costs apply a published city-wide rate "
            "to the mapped reach length, and the substation cost is assumed.",
            "Road blocking uses a proxy rule, not flood depth or extent.",
            "Which facilities and drains each substation and road serves is assumed.",
            "Only one route to each facility is modelled, so real alternative routes are ignored.",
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
                     "(range 3.9 to 11.3) from published Bengaluru figures, and the substation "
                     "cost is assumed.",
            "nature": "Nature-based measures cut a set share of one catchment's runoff or add "
                      "storage there. The effects and their costs are assumed, and site space is "
                      "not checked.",
        },
    )


class _Datasets(dict):
    """The registered datasets, plus neighbourhoods built on demand (``area_<drain id>``).

    Iterating lists only the registered ones.
    """

    def __missing__(self, area_id: str) -> Dataset:
        from . import areas  # here: areas builds on this module

        return areas.dataset(area_id)

    def __contains__(self, area_id) -> bool:
        if super().__contains__(area_id):
            return True
        try:
            self[area_id]
        except (KeyError, TypeError):
            return False
        return True


DATASETS: Dict[str, Dataset] = _Datasets({
    dataset.area_id: dataset
    for dataset in (
        _koramangala_real(),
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
})
