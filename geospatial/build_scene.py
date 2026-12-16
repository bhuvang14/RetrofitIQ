"""Build the 3D scene for the real corridor: mapped buildings, streets and drains.

    python geospatial/build_scene.py --osm map.json --drains DIR

Takes the drains folder build_corridor.py uses and a wider map extract
(SCENE_BBOX below). Building outlines, streets and drain
lines come from the sources; a height is assumed wherever the map records none.
"""

from __future__ import annotations

import argparse
import glob
import json
import math
from pathlib import Path

import networkx as nx

from build_corridor import BBOX, HERE, ROOT, Map, lines, metres

# Wider than the model's box to the north and sides, so the last drain has its neighbours.
SCENE_BBOX = (12.9305, 77.6210, 12.9440, 77.6290)
LAT0, LON0 = (BBOX[0] + BBOX[2]) / 2, (BBOX[1] + BBOX[3]) / 2
FLOOR_M, ASSUMED_FLOORS = 3.2, 3
# How close a building must be to count as near the flooding. Both are assumptions.
NEAR_ROAD_M, NEAR_DRAIN_M = 30, 80
ROAD_WIDTH_M = {"primary": 16, "secondary": 13, "tertiary": 10, "residential": 7,
                "unclassified": 7, "living_street": 6, "service": 4}


def xz(point):
    """(lat, lon) to metres east and metres south of the middle of the area."""
    return [round((point[1] - LON0) * 108_500, 1), round((LAT0 - point[0]) * 110_900, 1)]


def in_scene(point) -> bool:
    south, west, north, east = SCENE_BBOX
    return south <= point[0] <= north and west <= point[1] <= east


def build(osm_path: Path, drain_folder: Path) -> dict:
    osm = Map(osm_path)
    buildings, streets = [], []
    for way in osm.elements:
        tags = way.get("tags", {})
        if way["type"] != "way":
            continue
        points = [osm.points[i] for i in way["nodes"] if i in osm.points]
        if "building" in tags and len(points) > 3 and any(map(in_scene, points)):
            floors = tags.get("building:levels", "")
            known = floors.isdigit()
            height = (int(floors) if known else ASSUMED_FLOORS) * FLOOR_M
            buildings.append({"p": [xz(p) for p in points[:-1]], "h": round(height, 1),
                              "known": known})
        elif tags.get("highway") in ROAD_WIDTH_M and any(map(in_scene, points)):
            streets.append({"p": [xz(p) for p in points], "w": ROAD_WIDTH_M[tags["highway"]]})

    drains = []
    for path in sorted(glob.glob(str(drain_folder / "*.kml"))):
        head = Path(path).read_text(encoding="utf-8", errors="replace")[:3000]
        if "<name>swd_primary</name>" in head or "<name>swd_secondary</name>" in head:
            drains += [[xz(p) for p in line] for line in lines(Path(path)) if any(map(in_scene, line))]

    # the model's road links, laid along the real streets between their two points
    corridor = json.loads((HERE / "koramangala_80ft_real.json").read_text(encoding="utf-8"))
    place = {n["id"]: (n["attributes"]["lat"], n["attributes"]["lon"])
             for n in corridor["nodes"]}
    paths = {}
    for edge in corridor["edges"]:
        if edge["attributes"].get("kind") == "road":
            a, b = edge["source"], edge["target"]
            route = nx.shortest_path(osm.roads, osm.nearest(place[a]), osm.nearest(place[b]),
                                     weight="weight")
            paths[f"{a}|{b}"] = [xz(osm.points[n]) for n in route]
    mark_neighbours(buildings, paths, {n["id"]: xz(place[n["id"]]) for n in corridor["nodes"]
                                       if n["layer"] == "drainage"})
    return {"nearRoadM": NEAR_ROAD_M, "nearDrainM": NEAR_DRAIN_M,
            "attribution": "Map data (c) OpenStreetMap contributors (ODbL); drains from OpenCity.",
            "origin": [LAT0, LON0], "assumed_floors": ASSUMED_FLOORS,
            "buildings": buildings, "streets": streets, "drains": drains, "roadPaths": paths}


def distance_to_line(point, line) -> float:
    best = math.inf
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        dx, dz = bx - ax, bz - az
        along = ((point[0] - ax) * dx + (point[1] - az) * dz) / ((dx * dx + dz * dz) or 1)
        along = max(0.0, min(1.0, along))
        best = min(best, math.hypot(point[0] - ax - along * dx, point[1] - az - along * dz))
    return best


def mark_neighbours(buildings: list, paths: dict, drains: dict) -> None:
    """Note which road points (``r``) and drains (``d``) each building is close to."""
    halves = []
    for key, path in paths.items():
        first, second = key.split("|")
        middle = math.ceil(len(path) / 2)  # the view splits each link the same way
        halves += [(first, path[:middle]), (second, path[middle - 1:])]
    for building in buildings:
        centre = [sum(axis) / len(building["p"]) for axis in zip(*building["p"])]
        roads = sorted({road for road, line in halves
                        if distance_to_line(centre, line) <= NEAR_ROAD_M})
        near = sorted(d for d, at in drains.items() if math.dist(centre, at) <= NEAR_DRAIN_M)
        if roads:
            building["r"] = roads
        if near:
            building["d"] = near


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--osm", type=Path, required=True)
    parser.add_argument("--drains", type=Path, required=True)
    args = parser.parse_args()
    scene = build(args.osm, args.drains)
    out = ROOT / "frontend" / "src" / "scene" / "koramangala.json"
    out.write_text(json.dumps(scene, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print({k: len(v) for k, v in scene.items() if isinstance(v, (list, dict))},
          f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
