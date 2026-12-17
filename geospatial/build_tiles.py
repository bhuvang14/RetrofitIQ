"""Cut the city map into vector tiles: frontend/public/tiles/city.pmtiles.

    pip install -r geospatial/requirements-etl.txt
    python geospatial/build_tiles.py --drains DIR

Drains and facilities come from the city store (run ``build_city.py`` first);
tertiary drains, which are context only, come from their KML layer.
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # for the sibling modules
import city_store  # noqa: E402
from build_city import TERTIARY  # noqa: E402
from build_corridor import drain_file, lines  # noqa: E402

OUTPUT = city_store.ROOT / "frontend" / "public" / "tiles" / "city.pmtiles"
ZOOMS = range(10, 15)
#: the zoom from which each layer is included; drains are always there
FROM_ZOOM = {"drains": 10, "facilities": 12, "tertiary": 13}
EXTENT = 4096
BUFFER = 64


def world(lat: float, lon: float) -> tuple:
    """Web Mercator position in [0, 1], y growing southwards."""
    y = math.asinh(math.tan(math.radians(lat)))
    return ((lon + 180) / 360, (1 - y / math.pi) / 2)


def features(drain_folder: Path) -> list:
    """(layer, geometry in world units, properties)."""
    db = city_store.open_store()
    found = []
    for row in db.execute(
            "SELECT s.drain_id, s.geometry, d.catchment_id, d.attributes FROM drain_segments s "
            "JOIN drain_nodes d ON d.id = s.drain_id ORDER BY s.drain_id"):
        found.append(("drains", [world(*p) for p in json.loads(row["geometry"])],
                      {"id": row["drain_id"], "catchment": row["catchment_id"],
                       "kind": json.loads(row["attributes"])["drain_class"]}))
    for row in db.execute("SELECT id, attributes FROM facilities ORDER BY id"):
        item = json.loads(row["attributes"])
        found.append(("facilities", [world(item["lat"], item["lon"])],
                      {"id": row["id"], "name": item["name"], "service": item["service_type"]}))
    db.close()
    for line in lines(drain_file(drain_folder, TERTIARY)):
        if len(line) > 1:
            found.append(("tertiary", [world(*p) for p in line], {}))
    return found


def tiles_of(shape, zoom: int) -> tuple:
    """Every tile whose buffered square may touch the shape's bounding box."""
    size = 2 ** zoom
    margin = BUFFER / EXTENT
    xs, ys = [p[0] * size for p in shape], [p[1] * size for p in shape]
    for x in range(int(min(xs) - margin), int(max(xs) + margin) + 1):
        for y in range(int(min(ys) - margin), int(max(ys) + margin) + 1):
            yield x, y


def encode(zoom: int, x: int, y: int, content: dict) -> bytes:
    import mapbox_vector_tile
    from shapely.geometry import LineString, Point, box

    size = 2 ** zoom
    square = box(-BUFFER, -BUFFER, EXTENT + BUFFER, EXTENT + BUFFER)
    layers = []
    for name in sorted(content):
        shapes = []
        for shape, properties in content[name]:
            local = [((p[0] * size - x) * EXTENT, (p[1] * size - y) * EXTENT) for p in shape]
            geometry = Point(local[0]) if len(local) == 1 else LineString(local).simplify(8)
            clipped = geometry.intersection(square)
            if not clipped.is_empty:
                shapes.append({"geometry": clipped, "properties": properties})
        if shapes:
            layers.append({"name": name, "features": shapes})
    if not layers:
        return b""
    return mapbox_vector_tile.encode(layers, default_options={"extents": EXTENT, "y_coord_down": True})


def build(drain_folder: Path, target: Path) -> int:
    from pmtiles.tile import Compression, TileType, zxy_to_tileid
    from pmtiles.writer import Writer

    everything = features(drain_folder)
    tiles = defaultdict(lambda: defaultdict(list))
    for layer, shape, properties in everything:
        for zoom in ZOOMS:
            if zoom >= FROM_ZOOM[layer]:
                for x, y in tiles_of(shape, zoom):
                    tiles[(zoom, x, y)][layer].append((shape, properties))

    drains = [p for layer, shape, _ in everything if layer == "drains" for p in shape]
    west, east = min(p[0] for p in drains), max(p[0] for p in drains)
    north, south = min(p[1] for p in drains), max(p[1] for p in drains)
    lon = lambda x: int((x * 360 - 180) * 1e7)  # noqa: E731
    lat = lambda y: int(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y)))) * 1e7)  # noqa: E731

    target.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with open(target, "wb") as handle:
        writer = Writer(handle)
        for zoom, x, y in sorted(tiles, key=lambda t: zxy_to_tileid(*t)):
            data = encode(zoom, x, y, tiles[(zoom, x, y)])
            if data:
                writer.write_tile(zxy_to_tileid(zoom, x, y), gzip.compress(data, mtime=0))
                written += 1
        writer.finalize(
            {"tile_type": TileType.MVT, "tile_compression": Compression.GZIP,
             "min_lon_e7": lon(west), "max_lon_e7": lon(east),
             "min_lat_e7": lat(south), "max_lat_e7": lat(north),
             "center_zoom": 11, "center_lon_e7": lon((west + east) / 2),
             "center_lat_e7": lat((north + south) / 2)},
            {"attribution": "Map data (c) OpenStreetMap contributors (ODbL); drains from OpenCity",
             "vector_layers": [{"id": name, "fields": {}} for name in FROM_ZOOM]})
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drains", type=Path, required=True)
    args = parser.parse_args()
    count = build(args.drains, OUTPUT)
    print(count, "tiles,", OUTPUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
