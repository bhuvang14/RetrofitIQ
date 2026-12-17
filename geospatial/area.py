"""A neighbourhood around one drain, small enough for the dashboard, and its 3D scene.

The area is the chosen drain and the reaches nearest upstream of it (then
downstream, if it is near the head), a few facilities served there, and one
route to each. Two simplifications, both repeated in the dashboard's limitations:

- water from upstream reaches left out is added to the catchment area of the
  reach it would enter;
- road points between junctions that share a drain are merged into one, which
  blocks and connects exactly as the chain did.
"""

from __future__ import annotations

import json
import math
import sys
from collections import deque
from pathlib import Path
from typing import Any, Dict, List

import networkx as nx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # for build_scene and its sibling imports

from build_corridor import metres  # noqa: E402
from build_scene import NEAR_DRAIN_M, NEAR_ROAD_M, ASSUMED_FLOORS, FLOOR_M, mark_neighbours  # noqa: E402

import city_store  # noqa: E402
import shapes  # noqa: E402

MAX_REACHES = 10
MIN_REACHES = 6  # fewer upstream than this: follow the water downstream too
MAX_FACILITIES = 8
FACILITY_REACH_M = 400.0
ROUTE_REACH_M = 700.0  # a route starts where it comes this close to the area's drains
SCENE_MARGIN_M = 150.0
MAX_BUILDINGS = 3000
GATEWAY = city_store.GATEWAY


class UnknownArea(KeyError):
    """No area can be made from this drain."""


def _reaches(connection, drain_id: str, downstream: Dict[str, str]) -> List[str]:
    feeders: Dict[str, List[str]] = {}
    for drain, below in downstream.items():
        if below:
            feeders.setdefault(below, []).append(drain)
    kept, queue = [], deque([drain_id])
    while queue and len(kept) < MAX_REACHES:
        drain = queue.popleft()
        kept.append(drain)
        queue.extend(sorted(feeders.get(drain, [])))
    if len(kept) < MIN_REACHES:
        kept += city_store.downstream_chain(connection, drain_id)[:MIN_REACHES - len(kept)]
    return kept


def build(connection, drain_id: str) -> Dict[str, Any]:
    """``{"payload": corridor payload, "paths": road polylines, "catchment_id": ...}``."""
    row = connection.execute("SELECT catchment_id FROM drain_nodes WHERE id = ?",
                             (drain_id,)).fetchone()
    if not row:
        raise UnknownArea(f"{drain_id} is not a mapped drain.")
    catchment_id = row[0]
    whole = city_store.extract(connection, catchment_id)
    nodes = {n["id"]: n for n in whole["nodes"]}
    at = {n: (d["attributes"].get("lat"), d["attributes"].get("lon")) for n, d in nodes.items()}
    downstream = {n: d["attributes"]["downstream"] for n, d in nodes.items() if d["layer"] == "drainage"}

    kept = _reaches(connection, drain_id, downstream)
    inside = set(kept)

    # the area sheds by reaches left out goes to the reach their water would enter
    extra = {drain: 0.0 for drain in kept}
    for drain, node in sorted((n, nodes[n]) for n in downstream if n not in inside):
        below = downstream[drain]
        while below and below not in inside:
            below = downstream[below]
        if below:
            extra[below] += node["attributes"]["area_ha"]

    drain_of, road_of, power_of = {}, {}, {}
    roads = nx.Graph()
    for edge in whole["edges"]:
        source, target, data = edge["source"], edge["target"], edge["attributes"]
        if data.get("link") == "drain":
            if target in inside:
                drain_of[source] = target
        elif data.get("link") == "power":
            power_of[target if source.startswith("pw_") else source] = (
                source if source.startswith("pw_") else target)
        elif data.get("kind") == "access":
            road_of[target] = source
        elif data.get("entry"):
            roads.add_edge(source, target, length=0.0)
        else:
            roads.add_edge(source, target, length=metres(at[source], at[target]))

    def distance(node):
        return min(metres(at[node], at[drain]) for drain in kept)

    found = [(n, d["attributes"], distance(n)) for n, d in nodes.items() if d["layer"] == "critical_service"]
    served = [f for f in found if f[0] in drain_of or road_of[f[0]] in drain_of or f[2] <= FACILITY_REACH_M]
    served.sort(key=lambda f: (-f[1]["priority_weight"], -f[1]["people_served"], f[2], f[0]))

    routes = {}
    paths = nx.single_source_dijkstra_path(roads, GATEWAY, weight="length")
    for facility, _attributes, _distance in served:
        path = paths.get(road_of[facility])
        if not path:
            continue
        start = len(path) - 1
        while start > 1 and distance(path[start - 1]) <= ROUTE_REACH_M:
            start -= 1
        routes[facility] = path[start:]
        if len(routes) == MAX_FACILITIES:
            break
    if not routes:
        raise UnknownArea(f"No mapped hospital, clinic or school is served near {drain_id}.")

    tree = nx.Graph()
    for path in routes.values():
        nx.add_path(tree, path)
        tree.add_edge(GATEWAY, path[0])
    ends = {road_of[f] for f in routes} | {path[0] for path in routes.values()}

    def passes_through(node):
        """A point a chain can absorb: between two points that share its drain."""
        return (node != GATEWAY and node not in ends and tree.degree(node) == 2
                and any(drain_of.get(n) == drain_of.get(node) for n in tree[node] if n != GATEWAY))

    # walk the tree outwards, keeping one point per run that blocks together
    links, lines = [], {}
    stand_for = {GATEWAY: GATEWAY}
    queue = deque([(GATEWAY, GATEWAY, [])])
    seen = {GATEWAY}
    while queue:
        node, last, trail = queue.popleft()
        for neighbour in sorted(tree[node]):
            if neighbour in seen:
                continue
            seen.add(neighbour)
            line = trail + [at[neighbour]]
            if passes_through(neighbour) and drain_of.get(neighbour) == drain_of.get(last) and last != GATEWAY:
                stand_for[neighbour] = last
                queue.append((neighbour, last, line))
                continue
            stand_for[neighbour] = neighbour
            links.append((last, neighbour))
            lines[(last, neighbour)] = ([at[last]] if last != GATEWAY else []) + line
            queue.append((neighbour, neighbour, []))

    road_ids = sorted({n for link in links for n in link} - {GATEWAY})
    power_ids = sorted({power_of[f] for f in routes if f in power_of})
    first = at[road_ids[0]]

    def copy(node_id, **changes):
        node = nodes[node_id]
        attributes, provenance = dict(node["attributes"]), dict(node["provenance"])
        for key, (value, label) in changes.items():
            attributes[key], provenance[key] = value, label
        return {"id": node_id, "layer": node["layer"], "attributes": attributes, "provenance": provenance}

    out = [copy(GATEWAY, name=("Roads coming into the area (synthetic)", "SYNTHETIC_ASSET"),
                lat=(first[0], "SYNTHETIC_ASSET"), lon=(first[1] - 0.0015, "SYNTHETIC_ASSET"))]
    out += [copy(r, drain=(drain_of.get(r), "USER_ASSUMPTION")) for r in road_ids]
    for drain in sorted(kept):
        attributes = nodes[drain]["attributes"]
        upstream = sorted(d for d in kept if downstream[d] == drain)
        out.append(copy(
            drain,
            area_ha=(round(attributes["area_ha"] + extra[drain], 3), "USER_ASSUMPTION"),
            downstream=(downstream[drain] if downstream[drain] in inside else None, "USER_ASSUMPTION"),
            upstream=(upstream[0] if upstream else None, "USER_ASSUMPTION")))
    out += [copy(f, drain=(drain_of.get(f), "USER_ASSUMPTION"), road=(road_of[f], "USER_ASSUMPTION"))
            for f in sorted(routes)]
    out += [copy(p) for p in power_ids]

    def edge(source, target, attributes):
        return {"source": source, "target": target, "attributes": attributes,
                "provenance": {key: "USER_ASSUMPTION" for key in attributes}}

    edges = [edge(a, b, {"kind": "road"}) for a, b in links]
    for facility in sorted(routes):
        edges.append(edge(road_of[facility], facility, {"kind": "access"}))
        if facility in power_of:
            edges.append(edge(facility, power_of[facility], {"link": "power"}))
    edges += [edge(n, drain_of[n], {"link": "drain"}) for n in road_ids + sorted(routes) if n in drain_of]

    name = min((metres(at[r], at[drain_id]), nodes[r]["attributes"]["name"]) for r in road_ids)[1]
    geometry = {drain: json.loads(connection.execute(
        "SELECT geometry FROM drain_segments WHERE drain_id = ?", (drain,)).fetchone()[0])
        for drain in kept}
    return {
        "payload": {"schema": "retrofitiq.layered_corridor.v1",
                    "corridor": {**whole["corridor"], "entry_road": GATEWAY},
                    "nodes": out, "edges": edges},
        "paths": {f"{a}|{b}": lines[(a, b)] for a, b in links},
        "geometry": geometry,
        "catchment_id": catchment_id,
        "road_name": name,
    }


def scene(area: Dict[str, Any], store: Path = shapes.STORE) -> Dict[str, Any]:
    """The 3D scene of one built area, in the shape the interface draws."""
    positions = {n["id"]: (n["attributes"]["lat"], n["attributes"]["lon"]) for n in area["payload"]["nodes"]}
    # substations can be far away; letting one set the frame would shrink the neighbourhood
    points = [positions[n["id"]] for n in area["payload"]["nodes"]
              if n["id"] != GATEWAY and n["layer"] != "power"]
    points += [p for line in area["geometry"].values() for p in line]
    lats, lons = [p[0] for p in points], [p[1] for p in points]
    north_m, east_m = SCENE_MARGIN_M / 110_900, SCENE_MARGIN_M / 108_500
    box = (min(lats) - north_m, min(lons) - east_m, max(lats) + north_m, max(lons) + east_m)
    origin = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)

    def xz(point):
        return [round((point[1] - origin[1]) * 108_500, 1), round((origin[0] - point[0]) * 110_900, 1)]

    def in_box(shape):
        return any(box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3] for p in shape["points"])

    drains = [[xz(p) for p in line] for line in area["geometry"].values()]
    paths = {key: [xz(p) for p in line] for key, line in area["paths"].items()}
    buildings = [{"p": [xz(p) for p in s["points"]], "h": s["size"], "known": s["known"]}
                 for s in shapes.within("building", *box, path=store) if in_box(s)]

    def middle(building):
        return [sum(axis) / len(building["p"]) for axis in zip(*building["p"])]

    flood = [p for line in drains for p in line]
    if len(buildings) > MAX_BUILDINGS:  # the ones nearest the drains matter most
        buildings.sort(key=lambda b: min(math.dist(middle(b), p) for p in flood))
        buildings = buildings[:MAX_BUILDINGS]

    # a facility with no mapped building near it gets a plain block to stand for it
    for node in area["payload"]["nodes"]:
        if node["layer"] != "critical_service":
            continue
        x, z = xz(positions[node["id"]])
        if not any(math.dist(middle(b), (x, z)) <= 40 for b in buildings):
            buildings.append({"p": [[x - 8, z - 8], [x + 8, z - 8], [x + 8, z + 8], [x - 8, z + 8]],
                              "h": ASSUMED_FLOORS * FLOOR_M, "known": False})

    mark_neighbours(buildings, paths, {n["id"]: xz(positions[n["id"]])
                                       for n in area["payload"]["nodes"] if n["layer"] == "drainage"})
    return {
        "nearRoadM": NEAR_ROAD_M, "nearDrainM": NEAR_DRAIN_M,
        "attribution": "Map data (c) OpenStreetMap contributors (ODbL); drains from OpenCity.",
        "origin": [round(origin[0], 6), round(origin[1], 6)],
        "size": [round((box[3] - box[1]) * 108_500), round((box[2] - box[0]) * 110_900)],
        "assumed_floors": ASSUMED_FLOORS,
        "buildings": buildings,
        "streets": [{"p": [xz(p) for p in s["points"]], "w": s["size"]}
                    for s in shapes.within("street", *box, path=store) if in_box(s)],
        "drains": drains,
        "roadPaths": paths,
    }
