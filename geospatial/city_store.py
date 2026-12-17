"""The city-wide store: one SQLite file, read one catchment at a time.

The store holds every mapped primary and secondary drain reach, the main roads
near them, named facilities and substations. ``extract`` returns one catchment
in the ``retrofitiq.layered_corridor.v1`` shape, so ``loader`` validates it and
the engine runs it unchanged. Built by ``build_city.py``.

Uses only the standard library's SQLite (with its R*Tree module): no database
server and no spatial extension.
"""

from __future__ import annotations

import gzip
import json
import shutil
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PACKED = HERE / "city" / "city.sqlite.gz"          # committed
CACHE = ROOT / "data" / "local-only" / "city.sqlite"  # unpacked on first use
GATEWAY = "rd_gateway"

SCHEMA = """
CREATE TABLE dataset_version (version TEXT PRIMARY KEY, retrieved_at TEXT, header TEXT);
CREATE TABLE catchments (
    catchment_id TEXT PRIMARY KEY, name TEXT, drains INTEGER, roads INTEGER, facilities INTEGER,
    power_nodes INTEGER, tertiary_lines INTEGER, tertiary_km REAL,
    min_lat REAL, min_lon REAL, max_lat REAL, max_lon REAL);
CREATE TABLE drain_nodes (id TEXT PRIMARY KEY, catchment_id TEXT, downstream TEXT,
    attributes TEXT, provenance TEXT);
CREATE INDEX drain_catchment ON drain_nodes (catchment_id);
CREATE INDEX drain_downstream ON drain_nodes (downstream);
CREATE TABLE drain_segments (drain_id TEXT PRIMARY KEY, geometry TEXT);
CREATE TABLE road_nodes (id TEXT PRIMARY KEY, attributes TEXT, provenance TEXT);
CREATE TABLE road_segments (source TEXT, target TEXT, attributes TEXT, provenance TEXT);
CREATE INDEX road_source ON road_segments (source);
CREATE INDEX road_target ON road_segments (target);
CREATE TABLE facilities (id TEXT PRIMARY KEY, attributes TEXT, provenance TEXT);
CREATE TABLE power_nodes (id TEXT PRIMARY KEY, attributes TEXT, provenance TEXT);
CREATE TABLE cross_links (catchment_id TEXT, source TEXT, target TEXT, attributes TEXT,
    provenance TEXT);
CREATE INDEX link_catchment ON cross_links (catchment_id);
CREATE TABLE catchment_assets (catchment_id TEXT, asset_id TEXT, PRIMARY KEY (catchment_id, asset_id));
CREATE TABLE assets (number INTEGER PRIMARY KEY, id TEXT UNIQUE, kind TEXT, lat REAL, lon REAL);
CREATE VIRTUAL TABLE assets_area USING rtree (number, min_lat, max_lat, min_lon, max_lon);
CREATE TABLE road_bridges (source TEXT, target TEXT);
CREATE TABLE road_articulation (id TEXT PRIMARY KEY);
CREATE TABLE road_betweenness (id TEXT PRIMARY KEY, score REAL);
CREATE TABLE provenance_ledger (catchment_id TEXT, provenance TEXT, value_count INTEGER);
"""

TABLE_OF_LAYER = {"drainage": "drain_nodes", "road": "road_nodes",
                  "critical_service": "facilities", "power": "power_nodes"}


class UnknownCatchment(KeyError):
    pass


def open_store(path: Optional[Path] = None) -> sqlite3.Connection:
    """Read-only connection; unpacks the committed store when the copy is older."""
    target = Path(path) if path else CACHE
    if path is None and (not target.exists() or target.stat().st_mtime < PACKED.stat().st_mtime):
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_suffix(".partial")
        with gzip.open(PACKED, "rb") as packed, open(partial, "wb") as out:
            shutil.copyfileobj(packed, out)
        partial.replace(target)
    connection = sqlite3.connect(f"{target.resolve().as_uri()}?mode=ro", uri=True,
                                 check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def version(connection: sqlite3.Connection) -> str:
    return connection.execute("SELECT version FROM dataset_version").fetchone()[0]


def list_catchments(connection: sqlite3.Connection) -> List[Dict[str, Any]]:
    return [dict(row) for row in connection.execute(
        "SELECT * FROM catchments ORDER BY drains DESC, catchment_id")]


def catchments_in(connection, south: float, west: float, north: float, east: float) -> List[str]:
    """Catchments with a drain inside a map view (spatial index lookup)."""
    return [row[0] for row in connection.execute(
        "SELECT DISTINCT d.catchment_id FROM assets_area r "
        "JOIN assets a ON a.number = r.number JOIN drain_nodes d ON d.id = a.id "
        "WHERE r.max_lat >= ? AND r.min_lat <= ? AND r.max_lon >= ? AND r.min_lon <= ? ORDER BY 1",
        (south, north, west, east))]


def upstream_closure(connection, drain_id: str) -> List[str]:
    """The drain and everything that flows into it."""
    return [row[0] for row in connection.execute(
        "WITH RECURSIVE up(id) AS (VALUES (?) UNION "
        "SELECT d.id FROM drain_nodes d JOIN up ON d.downstream = up.id) "
        "SELECT id FROM up ORDER BY id", (drain_id,))]


def downstream_chain(connection, drain_id: str) -> List[str]:
    """The drains its water passes through, nearest first."""
    return [row[0] for row in connection.execute(
        "WITH RECURSIVE down(id, step) AS (VALUES (?, 0) UNION "
        "SELECT d.downstream, down.step + 1 FROM drain_nodes d JOIN down ON d.id = down.id "
        "WHERE d.downstream IS NOT NULL) "
        "SELECT id FROM down WHERE step > 0 ORDER BY step", (drain_id,))]


def _node(row, layer: str, **extra) -> Dict[str, Any]:
    attributes, provenance = json.loads(row["attributes"]), json.loads(row["provenance"])
    for key, (value, label) in extra.items():
        attributes[key], provenance[key] = value, label
    return {"id": row["id"], "layer": layer, "attributes": attributes, "provenance": provenance}


def _edge(row) -> Dict[str, Any]:
    return {"source": row["source"], "target": row["target"],
            "attributes": json.loads(row["attributes"]), "provenance": json.loads(row["provenance"])}


def extract(connection, catchment_id: str, upstream_of: Optional[str] = None) -> Dict[str, Any]:
    """One catchment as a corridor payload.

    ``upstream_of`` keeps only that drain and what flows into it; their routing
    results are the same as in the whole catchment.

    Roads leaving the catchment are joined to one synthetic gateway, which is
    where reachability starts.
    """
    if not connection.execute("SELECT 1 FROM catchments WHERE catchment_id = ?",
                              (catchment_id,)).fetchone():
        raise UnknownCatchment(catchment_id)
    header = json.loads(connection.execute("SELECT header FROM dataset_version").fetchone()[0])

    def members(layer):
        table = TABLE_OF_LAYER[layer]
        return connection.execute(
            f"SELECT t.* FROM catchment_assets c JOIN {table} t ON t.id = c.asset_id "
            "WHERE c.catchment_id = ? ORDER BY t.id", (catchment_id,)).fetchall()

    drains = members("drainage")
    if upstream_of is not None:
        kept = set(upstream_closure(connection, upstream_of)) & {row["id"] for row in drains}
        if not kept:
            raise UnknownCatchment(f"{upstream_of} is not a drain of {catchment_id}")
        drains = [row for row in drains if row["id"] in kept]
    drain_ids = {row["id"] for row in drains}

    links = [_edge(row) for row in connection.execute(
        "SELECT * FROM cross_links WHERE catchment_id = ? ORDER BY source, target", (catchment_id,))]
    drain_of = {e["source"]: e["target"] for e in links if e["attributes"].get("link") == "drain"}

    def linked(row, layer):
        target = drain_of.get(row["id"])
        return _node(row, layer, drain=(target if target in drain_ids else None, "USER_ASSUMPTION"))

    roads = members("road")
    road_ids = {row["id"] for row in roads}
    road_edges, boundary = [], set()
    for row in connection.execute(
            "SELECT DISTINCT s.* FROM catchment_assets c JOIN road_segments s "
            "ON s.source = c.asset_id OR s.target = c.asset_id "
            "WHERE c.catchment_id = ? ORDER BY s.source, s.target", (catchment_id,)):
        inside = [row["source"] in road_ids, row["target"] in road_ids]
        if all(inside):
            road_edges.append(_edge(row))
        else:
            boundary.add(row["source"] if inside[0] else row["target"])

    gateway = {"id": GATEWAY, "layer": "road",
               "attributes": {"name": "Roads leaving the catchment (synthetic)", "drain": None},
               "provenance": {"name": "SYNTHETIC_ASSET", "drain": "USER_ASSUMPTION"}}
    entries = [{"source": GATEWAY, "target": road,
                "attributes": {"kind": "road", "entry": True},
                "provenance": {"kind": "USER_ASSUMPTION", "entry": "USER_ASSUMPTION"}}
               for road in sorted(boundary or road_ids)]  # a closed network: every road is an entry
    nodes = [gateway]  # first, so the engine takes it as the entry
    nodes += [linked(row, "road") for row in roads]
    nodes += [_node(row, "drainage") for row in drains]
    nodes += [linked(row, "critical_service") for row in members("critical_service")]
    nodes += [_node(row, "power") for row in members("power")]
    if upstream_of is not None:
        for node in nodes:  # the drain at the bottom of the closure discharges out of scope
            if node["layer"] == "drainage" and node["attributes"]["downstream"] not in drain_ids:
                node["attributes"]["downstream"] = None
    edges = entries + road_edges + [
        e for e in links if e["attributes"].get("link") != "drain" or e["target"] in drain_ids]
    return {"schema": "retrofitiq.layered_corridor.v1",
            "corridor": {**header, "entry_road": GATEWAY}, "nodes": nodes, "edges": edges}
