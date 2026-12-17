"""Build the city-wide store from downloaded map data.

    pip install -r geospatial/requirements-etl.txt
    python geospatial/build_city.py --osm southern-zone-latest.osm.pbf --drains DIR --retrieved 2026-12-17

Same inputs as ``build_valley.py``. Writes ``geospatial/city/city.sqlite.gz`` and
``geospatial/city/manifest.json``.

No catchment boundary file was available, so a catchment here is one connected
group of primary and secondary drain lines. Its outlet is assumed to be the drain
point furthest from the city centre. Tertiary drains are kept only as context:
a count and length per catchment.

The map extract is read once for the whole city; everything after it is worked
out catchment by catchment.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import shutil
import sqlite3
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parent))  # for the sibling modules
import city_store  # noqa: E402
from build_corridor import (ASSUMED, ESTIMATED, PEOPLE_SERVED, REAL, ROAD_DRAIN_REACH_M,  # noqa: E402
                            SERVICE, SYNTHETIC, drain_file, lines, metres, node)
from build_valley import (AREA_REACH_M, DESIGN_MM_H, SNAP_M, Nearby, drain_graph,  # noqa: E402
                          read_osm, reaches, simplify_roads, size_reaches)

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "city"
CITY_CENTRE = (12.9716, 77.5946)  # assumed reference point for flow direction
ACCESS_REACH_M = 1000.0
BETWEENNESS_SAMPLE = 400
TERTIARY = "blr_swd_tertiary.geojson"  # the layer name inside that KML


def catchment_groups(graph: nx.Graph) -> list:
    """Connected drain groups, largest first, in a stable order."""
    groups = [graph.subgraph(c) for c in nx.connected_components(graph)]
    groups = [g for g in groups if g.number_of_edges()]
    return sorted(groups, key=lambda g: (-g.size(weight="length"), min(g)))


def outlet_of(group: nx.Graph):
    primary = [v for a, b, d in group.edges(data=True) if d["kind"] == "primary" for v in (a, b)]
    return max(primary or group.nodes, key=lambda p: (metres(p, CITY_CENTRE), p))


def route(number: int, group: nx.Graph) -> tuple:
    """Reaches of one catchment with city-wide unique names, and vertex -> reach."""
    found, reach_of = reaches(group, outlet_of(group))
    rename = {old: f"dr_c{number:03d}_{old[3:]}" for old in found}
    found = {rename[name]: {**r, "downstream": rename.get(r["downstream"])} for name, r in found.items()}
    reach_of = {v: rename[name] for v, name in reach_of.items()}
    size_reaches(found)
    return found, reach_of


def within(point, grid: dict, reach_m: float) -> set:
    """Catchments with a drain vertex within ``reach_m``."""
    row = math.floor(point[0] * 110_900 / reach_m)
    column = math.floor(point[1] * 108_500 / reach_m)
    found = set()
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for number, vertex in grid.get((row + i, column + j), ()):
                if number not in found and metres(point, vertex) <= reach_m:
                    found.add(number)
    return found


def build(osm_path: Path, drain_folder: Path, retrieved: str, target: Path) -> dict:
    layers = {kind: lines(drain_file(drain_folder, f"swd_{kind}")) for kind in DESIGN_MM_H}
    graph = drain_graph(layers)
    groups = catchment_groups(graph)

    routed, geometry = {}, {}
    for number, group in enumerate(groups, 1):
        found, reach_of = route(number, group)
        routed[number] = (found, reach_of)
        geometry.update({name: r["path"] for name, r in found.items()})

    everywhere = Nearby(((v, v) for v in sorted(graph)), AREA_REACH_M)
    roads, _gateways, places = read_osm(osm_path, lambda p: everywhere.nearest(p) is not None)
    roads = simplify_roads(roads, set())

    grid = defaultdict(list)
    for number, group in enumerate(groups, 1):
        for v in sorted(group):
            grid[(math.floor(v[0] * 110_900 / AREA_REACH_M),
                  math.floor(v[1] * 108_500 / AREA_REACH_M))].append((number, v))

    road_point = {f"rd_{v}": roads.nodes[v]["point"] for v in sorted(roads)}
    road_index = Nearby(road_point.items(), ACCESS_REACH_M)
    substations = [p for p in places if p["amenity"] is None]
    if not substations:
        raise SystemExit("no substation inside the area")

    members = defaultdict(set)
    for road, point in road_point.items():
        for number in within(point, grid, AREA_REACH_M):
            members[number].add(road)

    facilities, facility_links = {}, {}
    for place in places:
        access = road_index.nearest(place["point"]) if place["amenity"] else None
        if not access:
            continue
        facility, road = f"f_{place['id']}", access[1]
        power = min(substations, key=lambda s: (metres(s["point"], place["point"]), s["id"]))
        facilities[facility] = (place, road, f"pw_{power['id']}")
        for number in within(place["point"], grid, AREA_REACH_M):
            members[number] |= {facility, road, f"pw_{power['id']}"}
    for number, (found, _) in routed.items():
        members[number] |= set(found)

    tertiary = defaultdict(lambda: [0, 0.0])
    for line in lines(drain_file(drain_folder, TERTIARY)):
        near = within(line[len(line) // 2], grid, AREA_REACH_M)
        if near:
            entry = tertiary[min(near)]
            entry[0] += 1
            entry[1] += sum(metres(a, b) for a, b in zip(line, line[1:])) / 1000

    version = write_store(target, retrieved, routed, geometry, roads, road_point, facilities,
                          substations, members, tertiary)
    return {"version": version, "catchments": len(groups), "drains": len(geometry),
            "roads": len(road_point), "facilities": len(facilities), "substations": len(substations),
            "tertiary_lines": sum(e[0] for e in tertiary.values())}


def write_store(target, retrieved, routed, geometry, roads, road_point, facilities, substations,
                members, tertiary) -> str:
    def dumps(value):
        return json.dumps(value, separators=(",", ":"), ensure_ascii=False, sort_keys=True)

    def position(point):
        return {"lat": (round(point[0], 6), REAL), "lon": (round(point[1], 6), REAL)}

    def row(item):
        return item["id"], dumps(item["attributes"]), dumps(item["provenance"])

    target.unlink(missing_ok=True)
    db = sqlite3.connect(target)
    db.executescript(city_store.SCHEMA)
    positions, kinds, records = {}, {}, {}

    for number, (found, _) in sorted(routed.items()):
        for name, r in sorted(found.items()):
            item = node(
                name, "drainage", capacity_m3s=(r["capacity_m3s"], ASSUMED),
                storage_m3=(r["storage_m3"], ASSUMED), area_ha=(r["area_ha"], ASSUMED),
                length_m=(round(r["length_m"], 1), ESTIMATED), drain_class=(r["kind"], REAL),
                upstream=(r["upstream"], ASSUMED), downstream=(r["downstream"], ASSUMED),
                node_type=(None, ASSUMED), power=(None, ASSUMED), upgrade=(None, SYNTHETIC),
                **position(r["point"]))
            db.execute("INSERT INTO drain_nodes VALUES (?,?,?,?,?)",
                       (name, f"c{number:03d}", r["downstream"], *row(item)[1:]))
            db.execute("INSERT INTO drain_segments VALUES (?,?)",
                       (name, dumps([[round(p[0], 6), round(p[1], 6)] for p in geometry[name]])))
            positions[name], kinds[name], records[name] = r["point"], "drain", item

    for road, point in sorted(road_point.items()):
        osm_id = int(road[3:])
        name = sorted(d["name"] for _a, _b, d in roads.edges(osm_id, data=True))[0]
        item = node(road, "road", name=(name, REAL), upgrade=(None, SYNTHETIC), **position(point))
        db.execute("INSERT INTO road_nodes VALUES (?,?,?)", row(item))
        positions[road], kinds[road], records[road] = point, "road", item
    for a, b in sorted(tuple(sorted((f"rd_{a}", f"rd_{b}"))) for a, b in roads.edges):
        db.execute("INSERT INTO road_segments VALUES (?,?,?,?)",
                   (a, b, dumps({"kind": "road"}), dumps({"kind": REAL})))

    for facility, (place, road, power) in sorted(facilities.items()):
        service, weight = SERVICE[place["amenity"]]
        low, base, high = PEOPLE_SERVED[service]
        item = node(
            facility, "critical_service", name=(place["name"], REAL), service_type=(service, REAL),
            priority_weight=(weight, ESTIMATED), road=(road, ASSUMED),
            people_served_low=(low, ASSUMED), people_served=(base, ASSUMED),
            people_served_high=(high, ASSUMED), power=(power, ASSUMED), **position(place["point"]))
        db.execute("INSERT INTO facilities VALUES (?,?,?)", row(item))
        positions[facility], kinds[facility], records[facility] = place["point"], "facility", item

    for place in substations:
        name = f"pw_{place['id']}"
        item = node(name, "power", heat_sensitive=(True, ASSUMED), capacity_mw=(5.0, ASSUMED),
                    load_mw=(2.0, ASSUMED), overhead_line_exposed=(True, ASSUMED),
                    upgrade=(None, SYNTHETIC), **position(place["point"]))
        db.execute("INSERT INTO power_nodes VALUES (?,?,?)", row(item))
        positions[name], kinds[name], records[name] = place["point"], "power", item

    assumed_link = lambda kind, key="link": (dumps({key: kind}), dumps({key: ASSUMED}))  # noqa: E731
    for number, (found, reach_of) in sorted(routed.items()):
        catchment = f"c{number:03d}"
        near = Nearby(((reach_of[v], v) for v in sorted(reach_of)), ROAD_DRAIN_REACH_M)
        inside = members[number]
        ledger = Counter()
        for asset in sorted(inside):
            db.execute("INSERT INTO catchment_assets VALUES (?,?)", (catchment, asset))
            ledger.update(records[asset]["provenance"].values())
            if kinds[asset] in ("road", "facility"):
                close = near.nearest(positions[asset])
                ledger[ASSUMED] += 1  # the drain link, or the assumption that there is none
                if close:
                    db.execute("INSERT INTO cross_links VALUES (?,?,?,?,?)",
                               (catchment, asset, close[1], *assumed_link("drain")))
                    ledger[ASSUMED] += 1
            if kinds[asset] == "facility":
                _place, road, power = facilities[asset]
                db.execute("INSERT INTO cross_links VALUES (?,?,?,?,?)",
                           (catchment, road, asset, *assumed_link("access", "kind")))
                db.execute("INSERT INTO cross_links VALUES (?,?,?,?,?)",
                           (catchment, asset, power, *assumed_link("power")))
                ledger[ASSUMED] += 2
        ledger[REAL] += sum(1 for a, b in roads.edges
                            if f"rd_{a}" in inside and f"rd_{b}" in inside)
        db.executemany("INSERT INTO provenance_ledger VALUES (?,?,?)",
                       [(catchment, label, count) for label, count in sorted(ledger.items())])

        counts = Counter(kinds[a] for a in inside)
        points = [positions[a] for a in sorted(found)]
        lat, lon = [p[0] for p in points], [p[1] for p in points]
        near_name = min((metres(p, points[0]), records[r]["attributes"]["name"])
                        for r, p in road_point.items())[1]
        extent = sum(r["length_m"] for r in found.values()) / 1000
        db.execute("INSERT INTO catchments VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                   (catchment, f"{extent:.1f} km of drains near {near_name}", counts["drain"],
                    counts["road"], counts["facility"], counts["power"], tertiary[number][0],
                    round(tertiary[number][1], 2), min(lat), min(lon), max(lat), max(lon)))

    for index, asset in enumerate(sorted(positions), 1):
        lat, lon = positions[asset]
        db.execute("INSERT INTO assets VALUES (?,?,?,?,?)", (index, asset, kinds[asset], lat, lon))
        db.execute("INSERT INTO assets_area VALUES (?,?,?,?,?)", (index, lat, lat, lon, lon))

    named = nx.relabel_nodes(roads, {v: f"rd_{v}" for v in roads})
    db.executemany("INSERT INTO road_bridges VALUES (?,?)",
                   sorted(tuple(sorted(e)) for e in nx.bridges(named)))
    db.executemany("INSERT INTO road_articulation VALUES (?)",
                   [(v,) for v in sorted(nx.articulation_points(named))])
    ordered = nx.Graph()  # insertion order fixes which nodes the seeded sample picks
    ordered.add_nodes_from(sorted(named))
    ordered.add_edges_from(sorted(tuple(sorted(e)) for e in named.edges))
    scores = nx.betweenness_centrality(ordered, k=min(BETWEENNESS_SAMPLE, len(ordered)), seed=1)
    db.executemany("INSERT INTO road_betweenness VALUES (?,?)",
                   [(v, round(scores[v], 8)) for v in sorted(scores)])

    digest = hashlib.sha256()
    for line in db.iterdump():
        if not line.startswith('INSERT INTO "assets_area'):
            digest.update(line.encode())
    version = f"bengaluru-city-{digest.hexdigest()[:10]}"
    header = {"name": "Bengaluru drain network (derived catchments)", "city": "Bengaluru",
              "attribution": "Map data (c) OpenStreetMap contributors (ODbL); stormwater drains from "
                             "OpenCity."}
    db.execute("INSERT INTO dataset_version VALUES (?,?,?)", (version, retrieved, dumps(header)))
    db.commit()
    db.execute("VACUUM")
    db.close()
    return version


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--osm", type=Path, required=True)
    parser.add_argument("--drains", type=Path, required=True)
    parser.add_argument("--retrieved", required=True, help="date the sources were downloaded")
    args = parser.parse_args()

    OUTPUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        raw = Path(folder) / "city.sqlite"
        summary = build(args.osm, args.drains, args.retrieved, raw)
        with open(raw, "rb") as source, open(city_store.PACKED, "wb") as out:
            with gzip.GzipFile(filename="", mode="wb", fileobj=out, mtime=0) as packed:
                shutil.copyfileobj(source, packed)

    def source(source_id, path, url, publisher, license_):
        return {"source_id": source_id, "source_url": url, "publisher": publisher,
                "license": license_, "retrieved_at": args.retrieved,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

    drains = "https://data.opencity.in/dataset/bengaluru-stormwater-drains-maps"
    manifest = {
        "area_id": "bengaluru_city", "dataset_version": summary.pop("version"),
        "feature_counts": summary, "snap_m": SNAP_M, "assumed_attributes_synthetic_flag": True,
        "sources": [source(
            "osm", args.osm,
            "https://download.geofabrik.de/asia/india/southern-zone/southern-zone-latest.osm.pbf",
            "OpenStreetMap contributors, extract by Geofabrik", "ODbL 1.0 (attribution required)")]
        + [source(f"swd_{kind}", drain_file(args.drains, TERTIARY if kind == "tertiary" else f"swd_{kind}"),
                  drains, "OpenCity (BBMP stormwater drain layers)",
                  "Reported as public domain; confirm on the dataset page")
           for kind in ("primary", "secondary", "tertiary")],
    }
    (OUTPUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                          encoding="utf-8", newline="\n")
    print(json.dumps(manifest["feature_counts"]), manifest["dataset_version"],
          city_store.PACKED.stat().st_size // 1024, "KB packed")


if __name__ == "__main__":
    main()
