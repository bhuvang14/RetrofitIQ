"""City screen: run one catchment from the city store.

The store is read one catchment at a time. Every number here comes from the same
engine as the corridor; this module only selects the scope and shapes the result.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sqlite3
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

import networkx as nx

from . import provenance
from .engine import MODEL_VERSION, cascade_engine, config, hazard_model

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from geospatial import city_store, loader  # noqa: E402

SCHEMA_VERSION = "1.0.0"
RUNS_VARIABLE = "RETROFITIQ_RUNS_DB"
MAX_STORED_RUNS = 2000
TOP_CHOKE_POINTS = 20
UNNAMED_ROAD = re.compile(r"[a-z_]+ road|")
UnknownCatchment = city_store.UnknownCatchment

LIMITATIONS = [
    "Catchments are connected groups of mapped drain lines, not official catchment boundaries.",
    "Flow direction is assumed: each catchment drains to its point furthest from the city centre.",
    "Drain capacities, storage and catchment areas are assumed by a design rule, so which drains "
    "overflow says little about which drains really do.",
    "Tertiary drains are not simulated.",
    "Only main roads are modelled, and one synthetic gateway stands for every road leaving a catchment.",
    "Which substation serves each facility is assumed; people served are assumed by service type.",
    "Outputs are not calibrated flood depths, surveyed municipal data or live warnings.",
]


def _rows(sql: str, args=()) -> List[sqlite3.Row]:
    db = city_store.open_store()
    try:
        return db.execute(sql, args).fetchall()
    finally:
        db.close()


def dataset_version() -> str:
    return _rows("SELECT version FROM dataset_version")[0][0]


def catalogue() -> Dict[str, Any]:
    db = city_store.open_store()
    try:
        return {"dataset_version": city_store.version(db),
                "catchments": city_store.list_catchments(db)}
    finally:
        db.close()


def ledger(catchment_id: str) -> Dict[str, Any]:
    """Provenance classes of the values stored for one catchment."""
    rows = _rows("SELECT provenance, value_count FROM provenance_ledger WHERE catchment_id = ?",
                 (catchment_id,))
    if not rows:
        raise UnknownCatchment(catchment_id)
    return {"catchment_id": catchment_id, "dataset_version": dataset_version(),
            **provenance.summarise({row[0]: row[1] for row in rows})}


@lru_cache(maxsize=8)
def _prepared(version: str, catchment_id: str, upstream_of: Optional[str]):
    """Everything about a scope that does not depend on the storm."""
    db = city_store.open_store()
    try:
        payload = city_store.extract(db, catchment_id, upstream_of)
        row = dict(db.execute("SELECT * FROM catchments WHERE catchment_id = ?",
                              (catchment_id,)).fetchone())
        between = dict(db.execute("SELECT id, score FROM road_betweenness").fetchall())
    finally:
        db.close()
    loader.validate(payload)
    graph = nx.Graph()
    for node in payload["nodes"]:
        graph.add_node(node["id"], layer=node["layer"], **node["attributes"])
    for edge in payload["edges"]:
        graph.add_edge(edge["source"], edge["target"], **edge["attributes"])
    network = hazard_model.network_from_graph(graph)
    paths = cascade_engine.network_topology(network)
    scores = cascade_engine.cascade_scores(network, hazard_model.Hazard(rain_depth_mm=0.0),
                                           precomputed=paths)
    scores.pop(city_store.GATEWAY, None)  # synthetic: losing it cuts off everything
    ranked = sorted((item for item in scores.items() if item[1] > 0),
                    key=lambda item: (-item[1], -between.get(item[0], 0.0), item[0]))
    summary = provenance.of_labels(item["provenance"] for item in payload["nodes"] + payload["edges"])
    top = ranked[:TOP_CHOKE_POINTS]
    return graph, network, top, _labels(graph, [n for n, _ in top]), summary, row


def _where(graph, asset_id: str) -> Dict[str, Any]:
    data = graph.nodes[asset_id]
    return {"asset_id": asset_id, "lat": data.get("lat"), "lon": data.get("lon")}


def _nearest_road(graph, asset_id: str) -> Optional[str]:
    """Name of the closest road that has one. Unnamed roads carry names like "primary road"."""
    here = graph.nodes[asset_id]
    scale = math.cos(math.radians(here["lat"]))
    named = (((data["lat"] - here["lat"]) ** 2 + ((data["lon"] - here["lon"]) * scale) ** 2,
              data["name"])
             for node, data in graph.nodes(data=True)
             if data["layer"] == config.LAYER_ROAD and node != city_store.GATEWAY
             and data.get("lat") is not None and not UNNAMED_ROAD.fullmatch(data.get("name") or ""))
    return min(named, default=(0.0, None))[1]


def _label(graph, asset_id: str) -> str:
    data = graph.nodes[asset_id]
    if data.get("name"):
        return data["name"]
    if data["layer"] != config.LAYER_POWER:
        return f"Drain reach {asset_id}"
    road = _nearest_road(graph, asset_id)
    return f"Substation near {road}" if road else f"Substation {asset_id}"


def _labels(graph, asset_ids) -> Dict[str, str]:
    """Labels that tell the listed assets apart."""
    labels = {n: _label(graph, n) for n in asset_ids}
    repeated = {text for text, count in Counter(labels.values()).items() if count > 1}
    return {n: f"{text} ({n})" if text in repeated else text for n, text in labels.items()}


def compute(request: Dict[str, Any]) -> Dict[str, Any]:
    version = dataset_version()
    graph, network, ranked, labels, summary, row = _prepared(
        version, request["catchment_id"], request.get("upstream_of"))
    hazard = hazard_model.Hazard(
        rain_depth_mm=request["rain_depth_mm"], duration_hours=request["duration_hours"],
        runoff_coefficient=request.get("runoff_coefficient", config.DEFAULT_RUNOFF_COEFFICIENT))
    result = cascade_engine.evaluate(network, hazard)

    layers: Dict[str, int] = {}
    for node, data in graph.nodes(data=True):
        if node != city_store.GATEWAY:
            layers[data["layer"]] = layers.get(data["layer"], 0) + 1
    overflow = {n: v for n, v in result.drain_overflow_m3.items() if v > 0}
    roads = sorted(result.blocked_roads)
    facility_steps = result.steps["t3_service_impact"]["lost_facilities"]
    facilities = []
    for item in facility_steps:
        data = graph.nodes[item["facility"]]
        facilities.append({**_where(graph, item["facility"]), "name": data["name"],
                           "service_type": data["service_type"], "reasons": item["reasons"],
                           "people_served": data["people_served"]})
    runoff = sum(hazard_model.runoff_volume_m3(hazard.runoff_coefficient, hazard.rain_depth_mm,
                                               drain.area_ha) for drain in network.drains.values())
    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": "city_" + hashlib.sha256(json.dumps(
            [version, MODEL_VERSION, request], sort_keys=True).encode()).hexdigest()[:12],
        "status": "COMPLETED",
        "dataset_version": version,
        "model_version": MODEL_VERSION,
        "request": request,
        "catchment": {key: row[key] for key in
                      ("catchment_id", "name", "tertiary_lines", "tertiary_km",
                       "min_lat", "min_lon", "max_lat", "max_lon")},
        "scope": {"drains": layers.get("drainage", 0), "roads": layers.get("road", 0),
                  "facilities": layers.get("critical_service", 0), "power_nodes": layers.get("power", 0)},
        "summary": {
            "overflowing_drains": len(overflow),
            "overflow_volume_m3": round(sum(overflow.values()), 1),
            "runoff_volume_m3": round(runoff, 1),
            "blocked_roads": len(roads),
            "facilities_lost": len(facilities),
            "people_affected": sum(f["people_served"] for f in facilities),
        },
        "affected": {
            "drains": [{**_where(graph, n), "overflow_m3": round(overflow[n], 1)} for n in sorted(overflow)],
            "roads": [{**_where(graph, n), "name": graph.nodes[n]["name"]} for n in roads],
            "facilities": facilities,
        },
        "choke_points": [{**_where(graph, n), "label": labels[n],
                          "layer": graph.nodes[n]["layer"], "score": score} for n, score in ranked],
        "provenance_summary": summary,
        "assumptions": [
            f"A road is treated as blocked when its drain overflows by at least "
            f"{config.ROAD_OVERFLOW_THRESHOLD_M3:g} m3.",
            f"Runoff coefficient used: {hazard.runoff_coefficient:g}.",
            "Choke points are the service lost when one asset alone fails, with no storm; ties are "
            "ordered by how many sampled road routes pass through.",
        ],
        "limitations": LIMITATIONS,
        "validation_status": "NOT_VALIDATED",
    }


# --- immutable run store ----------------------------------------------------

def _runs_db() -> sqlite3.Connection:
    path = Path(os.environ.get(RUNS_VARIABLE) or ROOT / "data" / "local-only" / "runs.sqlite")
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.executescript(
        "CREATE TABLE IF NOT EXISTS runs (run_id TEXT PRIMARY KEY, result TEXT NOT NULL);"
        "CREATE TRIGGER IF NOT EXISTS runs_no_update BEFORE UPDATE ON runs "
        "BEGIN SELECT RAISE(ABORT, 'runs are immutable'); END;"
        "CREATE TRIGGER IF NOT EXISTS runs_no_delete BEFORE DELETE ON runs "
        "BEGIN SELECT RAISE(ABORT, 'runs are immutable'); END;")
    return db


def load_run(run_id: str) -> Optional[Dict[str, Any]]:
    db = _runs_db()
    try:
        row = db.execute("SELECT result FROM runs WHERE run_id = ?", (run_id,)).fetchone()
    finally:
        db.close()
    return json.loads(row[0]) if row else None


def simulate(request: Dict[str, Any]) -> Dict[str, Any]:
    """Compute a run and keep it. A run already stored is never overwritten."""
    result = compute(request)
    db = _runs_db()
    try:
        with db:
            if db.execute("SELECT count(*) FROM runs").fetchone()[0] < MAX_STORED_RUNS:
                db.execute("INSERT OR IGNORE INTO runs VALUES (?, ?)",
                           (result["run_id"], json.dumps(result, sort_keys=True)))
    finally:
        db.close()
    return result
