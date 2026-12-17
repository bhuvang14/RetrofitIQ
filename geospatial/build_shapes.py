"""Cut building outlines and streets near the city's drains into map cells.

    pip install -r geospatial/requirements-etl.txt
    python geospatial/build_shapes.py --osm southern-zone-latest.osm.pbf

Writes ``geospatial/city/shapes.sqlite``; run ``build_city.py`` first. A height is
assumed wherever the map records none.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # for the sibling modules
import city_store  # noqa: E402
import shapes  # noqa: E402
from build_scene import ASSUMED_FLOORS, FLOOR_M, ROAD_WIDTH_M  # noqa: E402

NEAR_CELL_DEG = 0.0009  # about 100 m
NEAR_CELLS = 2  # keep what is within this many cells of a drain


def near_drains() -> set:
    db = city_store.open_store()
    found = set()
    for (geometry,) in db.execute("SELECT geometry FROM drain_segments"):
        points = json.loads(geometry)
        for a, b in zip(points, points[1:]):
            for i in range(11):
                lat = a[0] + (b[0] - a[0]) * i / 10
                lon = a[1] + (b[1] - a[1]) * i / 10
                row, col = int(lat / NEAR_CELL_DEG), int(lon / NEAR_CELL_DEG)
                for dr in range(-NEAR_CELLS, NEAR_CELLS + 1):
                    for dc in range(-NEAR_CELLS, NEAR_CELLS + 1):
                        found.add((row + dr, col + dc))
    db.close()
    return found


def build(osm_path: Path, target: Path) -> dict:
    import osmium  # only needed to rebuild

    near = near_drains()
    cells = defaultdict(list)
    reader = osmium.FileProcessor(str(osm_path)).with_locations().with_filter(
        osmium.filter.KeyFilter("building", "highway"))
    for item in reader:
        if not item.is_way():
            continue
        tags = {t.k: t.v for t in item.tags}
        points = [(n.location.lat, n.location.lon) for n in item.nodes if n.location.valid()]
        if not any((int(p[0] / NEAR_CELL_DEG), int(p[1] / NEAR_CELL_DEG)) in near for p in points):
            continue
        if "building" in tags and len(points) > 3:
            floors = tags.get("building:levels", "")
            known = floors.isdigit()
            height = (int(floors) if known else ASSUMED_FLOORS) * FLOOR_M
            cells[("building", *shapes.cell_of(points[0]))].append((points[:-1], height, known))
        elif tags.get("highway") in ROAD_WIDTH_M and len(points) > 1:
            width = ROAD_WIDTH_M[tags["highway"]]
            cells[("street", *shapes.cell_of(points[0]))].append((points, width, True))

    target.unlink(missing_ok=True)
    db = sqlite3.connect(target)
    db.executescript(shapes.SCHEMA)
    for key in sorted(cells):
        db.execute("INSERT INTO cells VALUES (?,?,?,?)", (*key, shapes.pack(sorted(cells[key]))))
    db.commit()
    db.execute("VACUUM")
    db.close()
    return {kind: sum(len(v) for k, v in cells.items() if k[0] == kind)
            for kind in ("building", "street")}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--osm", type=Path, required=True)
    args = parser.parse_args()
    print(build(args.osm, shapes.STORE), shapes.STORE.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
