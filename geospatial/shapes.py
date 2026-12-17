"""Building outlines and streets near the city's drains, stored by map cell.

``geospatial/city/shapes.sqlite`` is written by ``build_shapes.py``. Each cell is
one compressed blob, so reading an area touches only the cells around it.
"""

from __future__ import annotations

import sqlite3
import struct
import zlib
from pathlib import Path
from typing import Dict, List

STORE = Path(__file__).resolve().parent / "city" / "shapes.sqlite"
CELL_DEG = 0.005  # about 550 m
SCHEMA = ("CREATE TABLE cells (kind TEXT, row INTEGER, col INTEGER, data BLOB, "
          "PRIMARY KEY (kind, row, col));")
_HEAD = struct.Struct("<iiHBH")  # first point, size in decimetres, known, points
_STEP = struct.Struct("<hh")


def cell_of(point) -> tuple:
    return int(point[0] / CELL_DEG), int(point[1] / CELL_DEG)


def pack(shapes: List[tuple]) -> bytes:
    """``shapes`` are (points as (lat, lon), size in metres, known)."""
    out = bytearray()
    for points, size, known in shapes:
        lat, lon = round(points[0][0] * 1e6), round(points[0][1] * 1e6)
        out += _HEAD.pack(lat, lon, min(round(size * 10), 65535), known, len(points))
        for point in points[1:]:
            out += _STEP.pack(*(max(-32767, min(32767, round(value * 1e6) - base))
                                for value, base in zip(point, (lat, lon))))
    return zlib.compress(bytes(out), 9)


def unpack(data: bytes) -> List[Dict]:
    raw, at, found = zlib.decompress(data), 0, []
    while at < len(raw):
        lat, lon, size, known, count = _HEAD.unpack_from(raw, at)
        at += _HEAD.size
        points = [(lat / 1e6, lon / 1e6)]
        for _ in range(count - 1):
            north, east = _STEP.unpack_from(raw, at)
            at += _STEP.size
            points.append(((lat + north) / 1e6, (lon + east) / 1e6))
        found.append({"points": points, "size": size / 10, "known": bool(known)})
    return found


def within(kind: str, south: float, west: float, north: float, east: float,
           path: Path = STORE) -> List[Dict]:
    """Every shape of one kind (``building`` or ``street``) in the cells touching the box."""
    db = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        (low_row, low_col), (high_row, high_col) = cell_of((south, west)), cell_of((north, east))
        rows = db.execute(
            "SELECT data FROM cells WHERE kind = ? AND row BETWEEN ? AND ? AND col BETWEEN ? AND ? "
            "ORDER BY row, col", (kind, low_row, high_row, low_col, high_col)).fetchall()
    finally:
        db.close()
    return [shape for (data,) in rows for shape in unpack(data)]
