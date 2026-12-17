"""Build the Koramangala-Challaghatta valley network from downloaded map data.

    pip install -r geospatial/requirements-etl.txt
    python geospatial/build_valley.py --osm southern-zone-latest.osm.pbf --drains DIR --retrieved 2026-12-17

Inputs (not committed):
  --osm     https://download.geofabrik.de/asia/india/southern-zone/southern-zone-latest.osm.pbf
  --drains  the folder of KML files downloaded from
            https://data.opencity.in/dataset/bengaluru-stormwater-drains-maps

Writes three corridor files and a manifest into ``geospatial/valley/``.

No valley boundary file was available. The valley here is derived: the connected
set of primary and secondary drain lines that includes the 80 Feet Road corridor,
and the ground within ``AREA_REACH_M`` of those lines. Only locations, names and
road connectivity come from the sources. Flow direction, catchment areas,
capacities, storage, road entries, power links and people served are assumptions.

Tertiary drains are left out.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parent))  # for the sibling module
from build_corridor import (ASSUMED, BBOX, ESTIMATED, PEOPLE_SERVED, REAL, ROAD_DRAIN_REACH_M,
                            SERVICE, SYNTHETIC, cost_entry, drain_file, edge, lines, metres, node)

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "valley"
FILES = ("kc_roads.json", "kc_drains.json", "kc_services.json")  # roads first: the gateway is node one

SNAP_M = 15.0            # line ends this close are treated as joined
REACH_M = 200.0          # a drain reach is cut at this length
ROAD_PIECE_M = 250.0     # a road is cut at this length between junctions
# ground this close to a drain line belongs to the area. At 500 m the ribbon cut the
# roads into 64 pieces and only 21% of their length stayed connected; at 1000 m, 99%.
AREA_REACH_M = 1000.0
MIN_ROAD_SHARE = 0.9     # stop if the connected road network holds less than this
STRIP_WIDTH_M = 1000.0   # assumed width of ground draining to each metre of drain
RUNOFF_COEFFICIENT = 0.70
#: assumed rainfall each drain class is sized to carry from everything upstream, mm per hour
DESIGN_MM_H = {"secondary": 20.0, "primary": 30.0}
STORAGE_M3_PER_M = 1.0   # assumed
MAJOR_ROADS = {"motorway", "trunk", "primary", "secondary", "tertiary"}
MAJOR_ROADS |= {f"{kind}_link" for kind in MAJOR_ROADS}
GATEWAY_ROADS = {"motorway", "trunk", "primary"}
GATEWAY = "rd_gateway"


class Nearby:
    """Points in a grid, for "what is within r metres" questions."""

    def __init__(self, items, cell_m: float):
        self.cell_m = cell_m
        self.cells = defaultdict(list)
        for key, point in items:
            self.cells[self._cell(point)].append((key, point))

    def _cell(self, point):
        return (math.floor(point[0] * 110_900 / self.cell_m),
                math.floor(point[1] * 108_500 / self.cell_m))

    def nearest(self, point):
        """(distance, key) of the nearest item within one cell size, or None."""
        row, column = self._cell(point)
        found = [(metres(point, other), key)
                 for i in (-1, 0, 1) for j in (-1, 0, 1)
                 for key, other in self.cells.get((row + i, column + j), ())]
        found = [item for item in found if item[0] <= self.cell_m]
        return min(found) if found else None


# --- drains -----------------------------------------------------------------

def drain_graph(layers: dict) -> nx.Graph:
    """Vertices of every drain line, with line ends snapped onto neighbouring lines."""
    graph = nx.Graph()
    owner = []  # (vertex, line number)
    ends = []
    for number, (kind, line) in enumerate((kind, line) for kind in sorted(layers)
                                          for line in layers[kind]):
        points = [(round(p[0], 6), round(p[1], 6)) for p in line]
        for a, b in zip(points, points[1:]):
            if a != b and (not graph.has_edge(a, b) or kind == "primary"):
                graph.add_edge(a, b, length=metres(a, b), kind=kind)
        owner += [(p, number) for p in points]
        ends += [(points[0], number), (points[-1], number)]
    index = Nearby(((item, item[0]) for item in owner), SNAP_M)
    for point, number in ends:
        row, column = index._cell(point)
        others = [(metres(point, p), p) for i in (-1, 0, 1) for j in (-1, 0, 1)
                  for (p, line), _ in index.cells.get((row + i, column + j), ())
                  if line != number]
        if not others:
            continue
        distance, other = min(others)
        if 0 < distance <= SNAP_M and point in graph and other in graph:
            graph.add_edge(point, other, length=distance, kind=graph[point][next(iter(graph[point]))]["kind"])
    return graph


def valley_component(graph: nx.Graph) -> nx.Graph:
    def in_corridor(p):
        return BBOX[0] <= p[0] <= BBOX[2] and BBOX[1] <= p[1] <= BBOX[3]

    found = [c for c in nx.connected_components(graph) if any(map(in_corridor, c))]
    if not found:
        raise SystemExit("no drain line crosses the 80 Feet Road corridor")
    return graph.subgraph(max(found, key=len)).copy()


def reaches(graph: nx.Graph, outlet) -> tuple:
    """Cut the drains into reaches that flow along the shortest route to ``outlet``.

    Returns ``(reaches, reach_of_vertex)``. Lines that would close a loop are not
    part of any shortest route and are dropped.
    """
    distance, paths = nx.single_source_dijkstra(graph, outlet, weight="length")
    parent = {v: path[-2] for v, path in paths.items() if v != outlet}
    children = defaultdict(int)
    for v in parent.values():
        children[v] += 1

    since = {}
    starts = set()
    for v in sorted(parent, key=lambda v: (-distance[v], v)):  # furthest from the outlet first
        if children[v] != 1 or since.get(v, 0.0) >= REACH_M:
            starts.add(v)
            since[v] = 0.0
        down = parent[v]
        since[down] = max(since.get(down, 0.0), since.get(v, 0.0) + graph[v][down]["length"])

    names = {v: f"dr_{i:05d}" for i, v in enumerate(sorted(starts), 1)}
    found, reach_of = {}, {}
    for start in sorted(starts):
        v, length, path = start, 0.0, [start]
        while True:
            reach_of[v] = names[start]
            down = parent[v]
            length += graph[v][down]["length"]
            v = down
            path.append(v)
            if v in starts or v == outlet:
                break
        found[names[start]] = {
            "point": start, "length_m": length, "kind": graph[start][parent[start]]["kind"],
            "downstream": names.get(v), "path": path,
        }
    for name, reach in found.items():
        if reach["downstream"] is None:
            reach_of[outlet] = name
    return found, reach_of


def size_reaches(found: dict) -> None:
    """Assumed catchment area, capacity and storage of each reach."""
    upstream = defaultdict(list)
    for name, reach in found.items():
        if reach["downstream"]:
            upstream[reach["downstream"]].append(name)
    order = nx.DiGraph((name, r["downstream"]) for name, r in found.items() if r["downstream"])
    order.add_nodes_from(found)
    total = {}
    for name in nx.lexicographical_topological_sort(order):
        reach = found[name]
        reach["area_ha"] = round(reach["length_m"] * STRIP_WIDTH_M / 10_000, 3)
        feeders = sorted(upstream[name], key=lambda n: (-total[n], n))
        total[name] = reach["area_ha"] + sum(total[n] for n in feeders)
        reach["upstream"] = feeders[0] if feeders else None
        flow = RUNOFF_COEFFICIENT * DESIGN_MM_H[reach["kind"]] * total[name] * 10 / 3600
        reach["capacity_m3s"] = round(flow, 4)
        reach["storage_m3"] = round(reach["length_m"] * STORAGE_M3_PER_M, 1)


# --- roads and places -------------------------------------------------------

def read_osm(path: Path, inside) -> tuple:
    """Major road segments and named facilities and substations inside the area."""
    import osmium  # only needed to rebuild; see requirements-etl.txt

    roads, gateways, places = nx.Graph(), set(), []
    reader = osmium.FileProcessor(str(path)).with_locations().with_filter(
        osmium.filter.KeyFilter("highway", "amenity", "power"))
    for item in reader:
        tags = {t.k: t.v for t in item.tags}
        amenity, is_substation = tags.get("amenity"), tags.get("power") == "substation"
        if item.is_node():
            corners, refs = [(item.location.lat, item.location.lon)], [item.id]
        elif item.is_way():
            located = [(n.ref, (n.location.lat, n.location.lon)) for n in item.nodes if n.location.valid()]
            if not located:
                continue
            refs, corners = [r for r, _ in located], [p for _, p in located]
        else:
            continue  # sites mapped as relations are not read
        kind = tags.get("highway")
        if item.is_way() and kind in MAJOR_ROADS:
            for (a, p), (b, q) in zip(zip(refs, corners), zip(refs[1:], corners[1:])):
                p_in, q_in = inside(p), inside(q)
                if p_in and q_in:
                    roads.add_node(a, point=p)
                    roads.add_node(b, point=q)
                    roads.add_edge(a, b, length=metres(p, q), name=tags.get("name") or f"{kind} road")
                elif kind in GATEWAY_ROADS and p_in != q_in:
                    gateways.add(a if p_in else b)
        name = " ".join(tags.get("name", "").split())
        if (amenity in SERVICE and name) or is_substation:
            if item.is_way() and len(refs) > 1 and refs[0] == refs[-1]:
                corners = corners[:-1]
            point = tuple(sum(axis) / len(corners) for axis in zip(*corners))
            if inside(point):
                places.append({"id": f"{'n' if item.is_node() else 'w'}{item.id}", "point": point,
                               "amenity": amenity if amenity in SERVICE and name else None,
                               "name": name})
    return roads, gateways, sorted(places, key=lambda p: p["id"])


def simplify_roads(roads: nx.Graph, gateways: set) -> nx.Graph:
    """Keep junctions, gateways and a point every ``ROAD_PIECE_M``; join them up."""
    total = roads.size(weight="length")
    roads = roads.subgraph(max(nx.connected_components(roads), key=len))
    share = roads.size(weight="length") / total
    if share < MIN_ROAD_SHARE:
        raise SystemExit(f"only {share:.0%} of the road length is connected; widen AREA_REACH_M")
    keep = {v for v in roads if roads.degree(v) != 2 or v in gateways}
    keep = keep or {min(roads)}
    walked, links = set(), []
    for start in sorted(keep):
        for second in sorted(roads[start]):
            if frozenset((start, second)) in walked:
                continue
            last, previous, current, length = start, start, second, 0.0
            while True:
                walked.add(frozenset((previous, current)))
                length += roads[previous][current]["length"]
                name = roads[previous][current]["name"]
                if current in keep or length >= ROAD_PIECE_M:
                    links.append((last, current, name))
                    last, length = current, 0.0
                if current in keep:
                    break
                previous, current = current, next(n for n in sorted(roads[current]) if n != previous)
    simple = nx.Graph()
    for a, b, name in links:
        if a != b:
            simple.add_edge(a, b, name=name)
    for v in simple:
        simple.nodes[v]["point"] = roads.nodes[v]["point"]
    return simple


# --- assembly ---------------------------------------------------------------

def assemble(found: dict, reach_of: dict, roads: nx.Graph, gateways: set, places: list) -> dict:
    """The three corridor files, keyed by file name."""
    header = {"name": "Koramangala-Challaghatta valley drains (derived area)", "city": "Bengaluru",
              "note": "Locations, names and road connectivity come from OpenStreetMap and the BBMP "
                      "drain layers. Everything else is assumed. The valley outline is derived from "
                      "drain connectivity, not an official boundary.",
              "attribution": "Map data (c) OpenStreetMap contributors (ODbL); stormwater drains from "
                             "OpenCity."}
    drain_index = Nearby(((reach_of[v], v) for v in sorted(reach_of)), ROAD_DRAIN_REACH_M)

    def position(point):
        return {"lat": (round(point[0], 6), REAL), "lon": (round(point[1], 6), REAL)}

    drains = [node(
        name, "drainage", capacity_m3s=(r["capacity_m3s"], ASSUMED), storage_m3=(r["storage_m3"], ASSUMED),
        area_ha=(r["area_ha"], ASSUMED), length_m=(round(r["length_m"], 1), ESTIMATED),
        drain_class=(r["kind"], REAL), upstream=(r["upstream"], ASSUMED),
        downstream=(r["downstream"], ASSUMED), node_type=(None, ASSUMED), power=(None, ASSUMED),
        upgrade=(None, SYNTHETIC), **position(r["point"])) for name, r in sorted(found.items())]

    road_nodes = [node(GATEWAY, "road", name=("Roads leaving the area (synthetic)", SYNTHETIC),
                       drain=(None, ASSUMED), upgrade=(None, SYNTHETIC))]
    road_edges = []
    for osm_id in sorted(roads):
        point = roads.nodes[osm_id]["point"]
        near = drain_index.nearest(point)
        names = sorted(d["name"] for _a, _b, d in roads.edges(osm_id, data=True))
        road_nodes.append(node(f"rd_{osm_id}", "road", name=(names[0], REAL),
                               drain=(near[1] if near else None, ASSUMED), upgrade=(None, SYNTHETIC),
                               **position(point)))
        if near:
            road_edges.append(edge(f"rd_{osm_id}", near[1], link=("drain", ASSUMED)))
    for osm_id in sorted(gateways & set(roads)):
        road_edges.append(edge(GATEWAY, f"rd_{osm_id}", kind=("road", ASSUMED), entry=(True, ASSUMED)))
    road_edges += [edge(f"rd_{a}", f"rd_{b}", kind=("road", REAL))
                   for a, b in sorted(tuple(sorted(e)) for e in roads.edges)]

    substations = [p for p in places if p["amenity"] is None]
    if not substations:
        raise SystemExit("no substation inside the area")
    services = [node(
        f"pw_{p['id']}", "power", heat_sensitive=(True, ASSUMED), capacity_mw=(5.0, ASSUMED),
        load_mw=(2.0, ASSUMED), overhead_line_exposed=(True, ASSUMED), upgrade=(None, SYNTHETIC),
        **position(p["point"])) for p in substations]
    service_edges = []
    road_index = Nearby(((f"rd_{v}", roads.nodes[v]["point"]) for v in sorted(roads)), 1000.0)
    for place in places:
        access = road_index.nearest(place["point"]) if place["amenity"] else None
        if not access:
            continue  # a substation, or a facility more than 1 km from any major road
        service, weight = SERVICE[place["amenity"]]
        facility = f"f_{place['id']}"
        power = min(substations, key=lambda s: (metres(s["point"], place["point"]), s["id"]))
        near = drain_index.nearest(place["point"])
        low, base, high = PEOPLE_SERVED[service]
        services.append(node(
            facility, "critical_service", name=(place["name"], REAL), service_type=(service, REAL),
            priority_weight=(weight, ESTIMATED), road=(access[1], ASSUMED),
            people_served_low=(low, ASSUMED), people_served=(base, ASSUMED),
            people_served_high=(high, ASSUMED), drain=(near[1] if near else None, ASSUMED),
            power=(f"pw_{power['id']}", ASSUMED), **position(place["point"])))
        service_edges.append(edge(access[1], facility, kind=("access", ASSUMED)))
        service_edges.append(edge(facility, f"pw_{power['id']}", link=("power", ASSUMED)))

    def part(nodes, edges, **extra):
        return {"schema": "retrofitiq.layered_corridor.v1", "corridor": {**header, **extra},
                "nodes": nodes, "edges": edges}

    return dict(zip(FILES, (part(road_nodes, road_edges, entry_road=GATEWAY), part(drains, []),
                            part(services, service_edges))))


def build(osm_path: Path, drain_folder: Path) -> dict:
    layers = {kind: lines(drain_file(drain_folder, f"swd_{kind}")) for kind in DESIGN_MM_H}
    graph = valley_component(drain_graph(layers))
    # assumed: everything drains to the eastern end of the primary drain
    outlet = max((v for a, b, d in graph.edges(data=True) if d["kind"] == "primary" for v in (a, b)),
                 key=lambda p: (p[1], p[0]))
    found, reach_of = reaches(graph, outlet)
    size_reaches(found)

    area = Nearby(((v, v) for v in sorted(graph)), AREA_REACH_M)
    roads, gateways, places = read_osm(osm_path, lambda p: area.nearest(p) is not None)
    roads = simplify_roads(roads, gateways)
    return assemble(found, reach_of, roads, gateways, places)


def manifest(osm_path: Path, drain_folder: Path, retrieved: str, parts: dict) -> dict:
    def source(source_id, path, url, publisher, license_):
        return {"source_id": source_id, "source_url": url, "publisher": publisher,
                "license": license_, "retrieved_at": retrieved,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

    nodes = [n for part in parts.values() for n in part["nodes"]]
    lats = [n["attributes"]["lat"] for n in nodes if "lat" in n["attributes"]]
    lons = [n["attributes"]["lon"] for n in nodes if "lon" in n["attributes"]]
    counts = defaultdict(int)
    for item in nodes:
        counts[item["layer"]] += 1
    drains = "https://data.opencity.in/dataset/bengaluru-stormwater-drains-maps"
    return {
        "area_id": "koramangala_challaghatta_valley",
        "bbox_south_west_north_east": [min(lats), min(lons), max(lats), max(lons)],
        "feature_counts": dict(sorted(counts.items())),
        "assumed_attributes_synthetic_flag": True,
        "sources": [source(
            "osm", osm_path,
            "https://download.geofabrik.de/asia/india/southern-zone/southern-zone-latest.osm.pbf",
            "OpenStreetMap contributors, extract by Geofabrik", "ODbL 1.0 (attribution required)")]
        + [source(f"swd_{kind}", drain_file(drain_folder, f"swd_{kind}"), drains,
                  "OpenCity (BBMP stormwater drain layers)",
                  "Reported as public domain; confirm on the dataset page")
           for kind in sorted(DESIGN_MM_H)],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--osm", type=Path, required=True)
    parser.add_argument("--drains", type=Path, required=True)
    parser.add_argument("--retrieved", required=True, help="date the sources were downloaded")
    args = parser.parse_args()
    parts = build(args.osm, args.drains)
    OUTPUT.mkdir(exist_ok=True)
    for name, part in parts.items():
        (OUTPUT / name).write_text(json.dumps(part, separators=(",", ":"), ensure_ascii=False) + "\n",
                                   encoding="utf-8", newline="\n")
        print(name, len(part["nodes"]), "nodes", len(part["edges"]), "edges")
    summary = manifest(args.osm, args.drains, args.retrieved, parts)
    (OUTPUT / "manifest.json").write_text(json.dumps(summary, indent=2) + "\n",
                                          encoding="utf-8", newline="\n")
    print(summary["feature_counts"], summary["bbox_south_west_north_east"])


if __name__ == "__main__":
    main()
