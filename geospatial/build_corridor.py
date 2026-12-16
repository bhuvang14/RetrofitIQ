"""Build the real-geometry Koramangala corridor from downloaded map data.

    python geospatial/build_corridor.py --osm map.json --drains DIR --retrieved 2026-12-16

Inputs (not committed):
  --osm     https://api.openstreetmap.org/api/0.6/map.json?bbox=77.6215,12.9305,77.6285,12.9415
  --drains  the folder of KML files downloaded from
            https://data.opencity.in/dataset/bengaluru-stormwater-drains-maps

Writes the corridor JSON and upgrade catalogue beside this file, and
simulation-engine/data/manifest.json. The synthetic corridor is left untouched.

Only locations, street names and road connectivity come from the sources. Flow
direction, capacities, storage, areas, power links and costs are assumptions,
copied position by position from the synthetic corridor.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import networkx as nx

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BBOX = (12.9305, 77.6215, 12.9415, 77.6285)  # south, west, north, east

REAL, ASSUMED = "REAL_SOURCE_GEOMETRY", "USER_ASSUMPTION"
SYNTHETIC, ESTIMATED = "SYNTHETIC_ASSET", "ESTIMATED_ATTRIBUTE"

#: OpenStreetMap name -> node id. Eye and dental practices are left out.
FACILITIES = {
    "HCG, Koramangala": "f_hcg_hospital",
    "Koramangala Poly Clinic": "f_poly_clinic",
    "Chinmaya Vidyalaya, Koramangala": "f_chinmaya_school",
    "Everest High School": "f_everest_school",
}
SERVICE = {"hospital": ("hospital", 10.0), "clinic": ("clinic", 8.0), "school": ("school", 6.0)}
#: people relying on one facility on a working day, low / base / high, by service type.
#: Assumed for equity weighting: not enrolment, patient or census data.
PEOPLE_SERVED = {"hospital": (300, 600, 1200), "clinic": (75, 150, 300), "school": (250, 500, 1000)}
NOT_FOR_VEHICLES = {"footway", "path", "steps", "cycleway", "pedestrian", "construction", "corridor"}
ROAD_DRAIN_REACH_M = 200.0
SUBSTATION = "pw_substation"
#: assumed low / base / high; no source for substation hardening was verified
SUBSTATION_COST_INR = (1_600_000, 3_200_000, 6_400_000)
#: rupees per metre of drain, low / base / high, from published Bengaluru figures
DRAIN_COST_PER_M = (39_000, 107_000, 113_000)
COST_SOURCES = [
    {"used_for": "base: Rs 962 crore planned for about 90 km of concrete retaining walls",
     "title": "Citizen Matters, 1 December 2021",
     "url": "https://citizenmatters.in/cag-report-stormwater-drains-master-plan-encroachment/"},
    {"used_for": "low: Rs 1,658 crore spent against 428 km remodelled; "
                 "high: Rs 4,670 crore estimated for the remaining 414 km",
     "title": "Newslaundry, 13 September 2022",
     "url": "https://www.newslaundry.com/2023/12/15/2023/12/07/2022/09/13/"
            "bengaluru-floods-anatomy-of-a-drainage-system-gone-horribly-wrong"},
]
DRAIN_IDS = [f"dr_sw{i}" for i in range(1, 8)]
# wind exposure is assumed, in the same positions as on the synthetic corridor
DEBRIS_DRAINS = {"dr_sw3", "dr_sw4", "dr_sw6"}
TREE_FACILITIES = {"f_poly_clinic", "f_chinmaya_school", "f_everest_school"}


def metres(a, b) -> float:
    return math.hypot((a[0] - b[0]) * 110_900, (a[1] - b[1]) * 108_500)


def cost_entry(low, base, high, provenance, basis) -> dict:
    return {"cost_low_inr": low, "cost_base_inr": base, "cost_high_inr": high,
            "cost_provenance": provenance, "cost_basis": basis}


def drain_cost(length_m: float) -> dict:
    """Published city-wide rate applied to the mapped reach, to the nearest lakh."""
    low, base, high = (round(length_m * rate / 100_000) * 100_000 for rate in DRAIN_COST_PER_M)
    return cost_entry(
        low, base, high, ESTIMATED,
        f"{length_m:.0f} m of drain at Rs 10.7 crore per km (range 3.9 to 11.3), from published "
        "Bengaluru drain figures. Not a quote; reach length is measured between assumed points.")


def substation_cost() -> dict:
    return cost_entry(*SUBSTATION_COST_INR, ASSUMED,
                      "Assumed, with a range of half to double. No source was verified.")


#: (id, type, drain, description, cost low/base/high in rupees,
#:  runoff reduction low/base/high, added storage m3 low/base/high).
#: Every figure is an assumption: no source for these was verified.
NATURE_MEASURES = (
    ("UPG-N01", "bioswale", "dr_sw1", "Bioswale in the drain D1 catchment",
     (1_500_000, 3_000_000, 6_000_000), (0.10, 0.20, 0.35), (15, 30, 60)),
    ("UPG-N02", "permeable_paving", "dr_sw2", "Permeable paving in the drain D2 catchment",
     (4_000_000, 8_000_000, 16_000_000), (0.10, 0.25, 0.40), (0, 0, 0)),
    ("UPG-N03", "retention", "dr_sw6", "Retention buffer at drain D6",
     (6_000_000, 12_000_000, 24_000_000), (0.0, 0.05, 0.10), (80, 150, 250)),
)


def nature_upgrades() -> list:
    def spread(values):
        return dict(zip(("low", "base", "high"), values))

    return [
        {"id": upgrade_id, "node": node, "type": kind, "description": text,
         **cost_entry(*cost, ASSUMED, "Assumed cost, half to double. No source was verified."),
         "runoff_reduction": spread(reduction), "added_storage_m3": spread(storage),
         "effect_provenance": ASSUMED}
        for upgrade_id, kind, node, text, cost, reduction, storage in NATURE_MEASURES
    ]


def inside(point) -> bool:
    return BBOX[0] <= point[0] <= BBOX[2] and BBOX[1] <= point[1] <= BBOX[3]


def lines(path: Path) -> list:
    """Every line in a KML file as a list of (lat, lon)."""
    found = []
    for element in ET.parse(path).getroot().iter():
        if element.tag.endswith("coordinates") and element.text:
            found.append([(float(t.split(",")[1]), float(t.split(",")[0]))
                          for t in element.text.split()])
    return found


def drain_file(folder: Path, layer: str) -> Path:
    for path in sorted(glob.glob(str(folder / "*.kml"))):
        head = Path(path).read_text(encoding="utf-8", errors="replace")[:3000]
        if f"<name>{layer}</name>" in head:
            return Path(path)
    raise SystemExit(f"no KML named {layer!r} in {folder}")


def along(line: list, distance: float):
    """The point ``distance`` metres along a line."""
    for start, end in zip(line, line[1:]):
        step = metres(start, end)
        if step and distance <= step:
            share = distance / step
            return (start[0] + (end[0] - start[0]) * share, start[1] + (end[1] - start[1]) * share)
        distance -= step
    return line[-1]


def length(line: list) -> float:
    return sum(metres(a, b) for a, b in zip(line, line[1:]))


def drain_points(folder: Path) -> list:
    """Five points on the secondary drain, its junction with the primary, one below it."""
    primary = [line for line in lines(drain_file(folder, "swd_primary")) if any(map(inside, line))]
    secondary = [line for line in lines(drain_file(folder, "swd_secondary"))
                 if any(map(inside, line))]
    main = max(primary, key=length)
    feeder = max(secondary, key=length)

    def junction_index(point):
        return min(range(len(main)), key=lambda i: metres(main[i], point))

    # the feeder end that touches the primary drain is its downstream end (assumed)
    if metres(feeder[0], main[junction_index(feeder[0])]) < metres(
            feeder[-1], main[junction_index(feeder[-1])]):
        feeder = feeder[::-1]
    joint = junction_index(feeder[-1])
    if metres(feeder[-1], main[joint]) > 30:
        raise SystemExit("the secondary drain does not meet the primary drain")
    first = next(i for i, point in enumerate(feeder) if inside(point))
    reach = feeder[first:]
    span = length(reach)
    points = [along(reach, span * i / 5) for i in range(5)]
    # assumed to flow north: take the side of the junction whose far end is further north
    onward = main[joint:] if main[-1][0] > main[0][0] else main[joint::-1]
    return points + [main[joint], along(onward, 250)]


class Map:
    """The parts of an OpenStreetMap extract this corridor needs."""

    def __init__(self, path: Path):
        elements = json.loads(path.read_text(encoding="utf-8"))["elements"]
        self.points = {e["id"]: (e["lat"], e["lon"]) for e in elements if e["type"] == "node"}
        self.elements = elements
        self.roads = nx.Graph()
        for way in elements:
            tags = way.get("tags", {})
            if way["type"] != "way" or tags.get("highway") in NOT_FOR_VEHICLES | {None}:
                continue
            for a, b in zip(way["nodes"], way["nodes"][1:]):
                if inside(self.points[a]) and inside(self.points[b]):
                    self.roads.add_edge(a, b, weight=metres(self.points[a], self.points[b]),
                                        name=tags.get("name"))
        self.roads = self.roads.subgraph(max(nx.connected_components(self.roads), key=len)).copy()

    def places(self):
        """(name, tags, point) for every tagged feature."""
        for element in self.elements:
            tags = element.get("tags")
            if not tags:
                continue
            if element["type"] == "node":
                point = self.points[element["id"]]
            else:
                corners = [self.points[i] for i in element.get("nodes", []) if i in self.points]
                if not corners:
                    continue
                point = tuple(sum(axis) / len(corners) for axis in zip(*corners))
            yield " ".join(tags.get("name", "").split()), tags, point

    def nearest(self, point, among=None):
        return min(sorted(among or self.roads.nodes), key=lambda n: metres(self.points[n], point))

    def street(self, node) -> str:
        names = [d["name"] for _a, _b, d in self.roads.edges(node, data=True) if d["name"]]
        if "80 Feet Road" in names:
            return "80 Feet Road"
        return sorted(names)[0] if names else "Unnamed road"


def road_network(osm: Map, facility_points: list, drains: list):
    """Shortest real route from the entry to each facility, cut down to key points."""
    on_80ft = [n for a, b, d in osm.roads.edges(data=True) if d["name"] == "80 Feet Road"
               for n in (a, b)]
    entry = min(sorted(on_80ft), key=lambda n: osm.points[n][0])  # its southern end
    ends = [osm.nearest(point) for point in facility_points]
    tree = nx.Graph()
    for end in ends:
        nx.add_path(tree, nx.shortest_path(osm.roads, entry, end, weight="weight"))

    # every junction is kept, so the simplified network stays a tree with no invented loops
    junctions = sorted(n for n in tree if tree.degree(n) > 2)
    key = list(dict.fromkeys([entry, *ends, *junctions]))
    near_drains = [n for n in (osm.nearest(p, tree.nodes) for p in drains)
                   if min(metres(osm.points[n], p) for p in drains) <= ROAD_DRAIN_REACH_M]
    for node in sorted(near_drains):
        if all(metres(osm.points[node], osm.points[other]) > 60 for other in key):
            key.append(node)

    links = set()
    for start in key:  # walk the tree until the next key point
        stack = [(n, start) for n in tree[start]]
        while stack:
            node, previous = stack.pop()
            if node in key:
                links.add(frozenset((start, node)))
            else:
                stack += [(n, node) for n in tree[node] if n != previous]
    return entry, key, ends, sorted(sorted(pair) for pair in links)


def node(node_id, layer, **values):
    """``values`` maps attribute -> (value, provenance class)."""
    return {"id": node_id, "layer": layer,
            "attributes": {k: v[0] for k, v in values.items()},
            "provenance": {k: v[1] for k, v in values.items()}}


def edge(source, target, **values):
    return {"source": source, "target": target,
            "attributes": {k: v[0] for k, v in values.items()},
            "provenance": {k: v[1] for k, v in values.items()}}


def build(osm_path: Path, drain_folder: Path):
    synthetic = json.loads((HERE / "bengaluru_80ft_road_corridor.json").read_text(encoding="utf-8"))
    pattern = [n["attributes"] for n in synthetic["nodes"] if n["layer"] == "drainage"]
    synthetic_costs = {u["node"]: u["cost_base_inr"] for u in json.loads(
        (HERE / "upgrades.json").read_text(encoding="utf-8"))["upgrades"]}
    pattern_ids = [n["id"] for n in synthetic["nodes"] if n["layer"] == "drainage"]

    osm = Map(osm_path)
    drains = drain_points(drain_folder)

    found = {}
    for name, tags, point in osm.places():
        if name in FACILITIES and tags.get("amenity") in SERVICE:
            found[name] = (tags["amenity"], point)
    missing = sorted(set(FACILITIES) - set(found))
    substations = [point for _n, tags, point in osm.places() if tags.get("power") == "substation"]
    if missing or not substations:
        raise SystemExit(f"not found in the map extract: {missing or 'substation'}")

    order = [name for name in FACILITIES]
    entry, key, ends, road_links = road_network(osm, [found[n][1] for n in order], drains)
    road_id = {n: f"rd_{i:02d}" for i, n in enumerate(key, 1)}

    def nearest_drain(point):
        best = min(range(len(drains)), key=lambda i: metres(drains[i], point))
        return DRAIN_IDS[best], metres(drains[best], point)

    nodes, edges, upgrades = [], [], []

    def upgrade(node_id, kind, text, cost):
        upgrade_id = f"UPG-R{len(upgrades) + 1:02d}"
        upgrades.append({"id": upgrade_id, "node": node_id, "type": kind, "description": text, **cost})
        return upgrade_id

    for i, (drain_id, point) in enumerate(zip(DRAIN_IDS, drains)):
        base = pattern[i]
        upgrade_id = upgrade(drain_id, "drain", f"Enlarge stormwater drain D{i + 1}",
                             drain_cost(metres(point, drains[i + 1]))) \
            if pattern_ids[i] in synthetic_costs else None
        nodes.append(node(
            drain_id, "drainage",
            capacity_m3s=(base["capacity_m3s"], ASSUMED), storage_m3=(base["storage_m3"], ASSUMED),
            area_ha=(base["area_ha"], ASSUMED),
            upstream=(DRAIN_IDS[i - 1] if i else None, ASSUMED),
            downstream=(DRAIN_IDS[i + 1] if i + 1 < len(DRAIN_IDS) else None, ASSUMED),
            node_type=(None, ASSUMED), power=(None, ASSUMED), upgrade=(upgrade_id, SYNTHETIC),
            lat=(round(point[0], 6), REAL), lon=(round(point[1], 6), REAL)))
        if drain_id in DEBRIS_DRAINS:
            nodes[-1]["attributes"]["debris_exposed"] = True
            nodes[-1]["provenance"]["debris_exposed"] = ASSUMED
    # flow between drains is carried by upstream/downstream, as in the synthetic corridor

    for source in key:
        point = osm.points[source]
        drain_id, distance = nearest_drain(point)
        linked = drain_id if distance <= ROAD_DRAIN_REACH_M else None
        nodes.append(node(
            road_id[source], "road", name=(osm.street(source), REAL), drain=(linked, ASSUMED),
            upgrade=(None, SYNTHETIC), lat=(round(point[0], 6), REAL),
            lon=(round(point[1], 6), REAL)))
        if linked:
            edges.append(edge(road_id[source], linked, link=("drain", ASSUMED)))

    for a, b in road_links:
        values = {"kind": ("road", REAL)}
        if entry in (a, b):
            values["entry"] = (True, ASSUMED)
        edges.append(edge(road_id[a], road_id[b], **values))

    lat, lon = substations[0]
    substation_upgrade = upgrade(SUBSTATION, "power", "Harden the substation", substation_cost())
    nodes.append(node(
        SUBSTATION, "power", heat_sensitive=(True, ASSUMED), capacity_mw=(5.0, ASSUMED),
        load_mw=(2.0, ASSUMED), overhead_line_exposed=(True, ASSUMED),
        upgrade=(substation_upgrade, SYNTHETIC),
        lat=(round(lat, 6), REAL), lon=(round(lon, 6), REAL)))

    for name, end in zip(order, ends):
        amenity, point = found[name]
        service, weight = SERVICE[amenity]
        drain_id, _distance = nearest_drain(point)
        facility = FACILITIES[name]
        nodes.append(node(
            facility, "critical_service", name=(name, REAL), service_type=(service, REAL),
            priority_weight=(weight, ESTIMATED), road=(road_id[end], ASSUMED),
            people_served_low=(PEOPLE_SERVED[service][0], ASSUMED),
            people_served=(PEOPLE_SERVED[service][1], ASSUMED),
            people_served_high=(PEOPLE_SERVED[service][2], ASSUMED),
            drain=(drain_id, ASSUMED), power=(SUBSTATION, ASSUMED),
            lat=(round(point[0], 6), REAL), lon=(round(point[1], 6), REAL)))
        edges.append(edge(road_id[end], facility, kind=("access", ASSUMED)))
        if facility in TREE_FACILITIES:
            road = next(n for n in nodes if n["id"] == road_id[end])
            road["attributes"]["tree_exposed"] = True
            road["provenance"]["tree_exposed"] = ASSUMED
        edges.append(edge(facility, SUBSTATION, link=("power", ASSUMED)))

    corridor = {
        "schema": "retrofitiq.layered_corridor.v1",
        "corridor": {
            "name": "80 Feet Road, Koramangala (mapped locations)",
            "city": "Bengaluru",
            "note": "Locations, street names and road connectivity come from OpenStreetMap and the "
                    "BBMP stormwater drain layers. Hydraulic, power and cost values are assumptions.",
            "entry_road": road_id[entry],
            "attribution": "Map data (c) OpenStreetMap contributors (ODbL); stormwater drains from "
                           "OpenCity.",
        },
        "nodes": nodes,
        "edges": edges,
    }
    catalogue = {
        "schema": "retrofitiq.upgrades.v1",
        "corridor": corridor["corridor"]["name"],
        "data_file": "koramangala_80ft_real.json",
        "currency": "INR",
        "cost_note": "Screening estimates, not quotes. Drain costs apply a published city-wide rate to "
                     "the mapped reach length; the substation cost is assumed.",
        "cost_sources": COST_SOURCES,
        "upgrades": upgrades + nature_upgrades(),
    }
    return corridor, catalogue


def manifest(osm_path: Path, drain_folder: Path, retrieved: str, corridor: dict) -> dict:
    def source(source_id, layer, path, url, publisher, license_, features):
        return {
            "source_id": source_id, "layer_name": layer, "source_url": url,
            "publisher": publisher, "license": license_, "retrieved_at": retrieved,
            "source_vintage": "not stated", "original_crs": "EPSG:4326",
            "processing_steps": ["clip to bounding box", "select and simplify for the corridor"],
            "feature_count": features, "provenance_class": REAL, "synthetic_flag": False,
            "limitations": "Position only; says nothing about capacity, depth, direction or "
                           "condition. Not field-verified.",
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }

    drains = "https://data.opencity.in/dataset/bengaluru-stormwater-drains-maps"
    opencity = "OpenCity (BBMP stormwater drain layers)"
    unverified = "Reported as public domain; confirm on the dataset page"
    sources = [source(
        "osm", "roads, facilities, substation", osm_path,
        "https://api.openstreetmap.org/api/0.6/map.json?bbox=77.6215,12.9305,77.6285,12.9415",
        "OpenStreetMap contributors", "ODbL 1.0 (attribution required)", len(corridor["nodes"]))]
    for layer in ("swd_primary", "swd_secondary"):
        path = drain_file(drain_folder, layer)
        sources.append(source(layer, "drains", path, drains, opencity, unverified, len(lines(path))))
    return {"area_id": "koramangala_80ft_real", "bbox_south_west_north_east": list(BBOX),
            "assumed_attributes_synthetic_flag": True, "sources": sources}


def write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--osm", type=Path, required=True)
    parser.add_argument("--drains", type=Path, required=True)
    parser.add_argument("--retrieved", required=True, help="date the sources were downloaded")
    args = parser.parse_args()
    corridor, catalogue = build(args.osm, args.drains)
    write(HERE / "koramangala_80ft_real.json", corridor)
    write(HERE / "upgrades_real.json", catalogue)
    write(ROOT / "simulation-engine" / "data" / "manifest.json",
          manifest(args.osm, args.drains, args.retrieved, corridor))
    for item in corridor["nodes"]:
        a = item["attributes"]
        print(item["id"], a.get("name", ""), a["lat"], a["lon"], a.get("drain", ""))
    for item in corridor["edges"]:
        if "kind" in item["attributes"]:
            print("  ", item["source"], "-", item["target"], item["attributes"]["kind"])


if __name__ == "__main__":
    main()
