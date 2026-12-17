"""What one neighbourhood's trouble does to the areas around it.

The whole catchment gets the same storm twice: once as it is, and once with no
water coming from the chosen area's drains (and its substations still working).
Whatever is worse outside the area in the first run is that area's knock-on.
Every number comes from the engine; this module only chooses the two runs.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, Set

import networkx as nx

from . import areas, city
from .engine import MODEL_VERSION, cascade_engine, config, hazard_model

from geospatial import city_store  # noqa: E402

#: extra overflow below this is rounding, not a knock-on
MIN_EXTRA_M3 = 1.0


@lru_cache(maxsize=4)
def _catchment(catchment_id: str) -> nx.Graph:
    db = city_store.open_store()
    try:
        payload = city_store.extract(db, catchment_id)
    finally:
        db.close()
    graph = nx.Graph()
    for node in payload["nodes"]:
        graph.add_node(node["id"], layer=node["layer"], **node["attributes"])
    for edge in payload["edges"]:
        graph.add_edge(edge["source"], edge["target"], **edge["attributes"])
    return graph


def _without_water(graph: nx.Graph, drains: Set[str]) -> nx.Graph:
    dry = graph.copy()
    for drain in drains:
        dry.nodes[drain]["area_ha"] = 0.0
    return dry


def spread(area_id: str, request: Dict[str, Any]) -> Dict[str, Any]:
    areas.dataset(area_id)  # raises UnknownArea for a bad id
    built = areas._built(areas.AREA_ID.fullmatch(area_id).group(1))
    inside = {n["id"] for n in built["payload"]["nodes"]}
    graph = _catchment(built["catchment_id"])
    own = {n for n in inside if n in graph and graph.nodes[n]["layer"] == config.LAYER_DRAINAGE}
    failed = sorted(set(request.get("failed_power", [])) & inside & set(graph))

    hazard = hazard_model.Hazard(rain_depth_mm=request["rain_depth_mm"],
                                 duration_hours=request["duration_hours"])
    threshold = request.get("road_overflow_m3")

    def evaluate(scenario_graph, failed_power):
        return cascade_engine.evaluate(hazard_model.network_from_graph(scenario_graph), hazard,
                                       failed_power=failed_power,
                                       road_overflow_threshold_m3=threshold)

    with_area = evaluate(graph, failed)
    without = evaluate(_without_water(graph, own), [])

    def where(asset_id):
        data = graph.nodes[asset_id]
        return {"asset_id": asset_id, "lat": data["lat"], "lon": data["lon"]}

    def lost(result):
        return {item["facility"]: item["reasons"]
                for item in result.steps["t3_service_impact"]["lost_facilities"]}

    drains = []
    for drain, volume in sorted(with_area.drain_overflow_m3.items()):
        extra = volume - without.drain_overflow_m3.get(drain, 0.0)
        if drain not in inside and extra > MIN_EXTRA_M3:
            drains.append({**where(drain), "extra_overflow_m3": round(extra, 1)})
    roads = [{**where(n), "name": graph.nodes[n]["name"]}
             for n in sorted(set(with_area.blocked_roads) - set(without.blocked_roads))
             if n not in inside and n != city_store.GATEWAY]
    before = lost(without)
    facilities = [{**where(n), "name": graph.nodes[n]["name"], "reasons": reasons,
                   "people_served": graph.nodes[n]["people_served"]}
                  for n, reasons in sorted(lost(with_area).items())
                  if n not in before and n not in inside]
    return {
        "area_id": area_id,
        "model_version": MODEL_VERSION,
        "rain_depth_mm": request["rain_depth_mm"],
        "summary": {
            "drains": len(drains),
            "extra_overflow_m3": round(sum(d["extra_overflow_m3"] for d in drains), 1),
            "roads": len(roads),
            "facilities": len(facilities),
            "people_affected": sum(f["people_served"] for f in facilities),
        },
        "drains": drains,
        "roads": roads,
        "facilities": facilities,
        "limitations": [
            "Knock-on is the difference between the same storm with and without water from this "
            "area's drains. It is a modelled comparison, not an observation.",
            "Water only moves downstream; backing up into areas upstream is not modelled.",
            "Areas on a separate drain network exchange no water in this model.",
            *city.LIMITATIONS,
        ],
    }
