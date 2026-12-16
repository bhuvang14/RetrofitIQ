"""Load the Bengaluru corridor dataset into a layered ``networkx`` graph.

The graph this module returns is in exactly the format consumed by
``simulation_engine.src.hazard_model.network_from_graph`` and produced by
``simulation_engine/tests/network_fixture.base_graph``:

* every node carries a ``layer`` attribute -- ``"drainage"``, ``"road"``,
  ``"power"`` or ``"critical_service"``;
* drainage nodes carry ``capacity_m3s``, ``storage_m3``, ``area_ha`` and the
  ``upstream`` / ``downstream`` chain pointers (plus ``node_type="pump"`` and a
  ``power`` dependency for pumped nodes);
* road nodes carry a ``drain`` attribute naming the drain whose overflow floods
  them;
* cross-layer links are edges tagged ``link="drain"`` (road -> drain) and
  ``link="power"`` (dependent -> substation), and a facility hangs off a road
  through a ``kind="access"`` edge;
* the corridor entry is marked with ``entry=True`` on a road-to-road edge, which
  is the convention ``network_from_graph`` reads.

Nothing here invents a source. Every value in the data file carries a
provenance class from the project's canonical data-honesty vocabulary (see
``PROVENANCE_CLASSES``), and :func:`load_corridor` refuses to build a graph
whose values are not all labelled.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional

import networkx as nx

#: Directory holding this module and its sibling data files.
GEOSPATIAL_DIR = Path(__file__).resolve().parent

#: The corridor dataset (nodes, edges, provenance labels, corridor metadata).
DATA_FILE = GEOSPATIAL_DIR / "bengaluru_80ft_road_corridor.json"

#: The allowed provenance classes -- the canonical data-honesty vocabulary from
#: ``PROJECT_CONTEXT.md``. A value is honest only if it is one of these and was
#: not invented from a source we do not have.
PROVENANCE_CLASSES = (
    "REAL_SOURCE_GEOMETRY",  # geometry from a documented source
    "ESTIMATED_ATTRIBUTE",   # published/derived estimate, not field-verified
    "SYNTHETIC_ASSET",       # generated example asset/structure for the prototype
    "USER_ASSUMPTION",       # team-selected parameter or modelling choice
    "MODELLED_OUTPUT",       # deterministic value calculated under declared inputs
)


class ProvenanceError(ValueError):
    """Raised when a value in the dataset has no (valid) provenance class."""


def _read_payload(path: Optional[Path] = None) -> Dict[str, Any]:
    source = Path(path) if path else DATA_FILE
    return json.loads(source.read_text(encoding="utf-8"))


def validate(payload: Dict[str, Any]) -> None:
    """Check that every node, edge and attribute carries a provenance class.

    Raises :class:`ProvenanceError` on the first unlabelled value, so a loader
    that silently drops provenance can never ship.
    """
    if payload.get("schema") != "retrofitiq.layered_corridor.v1":
        raise ProvenanceError(f"unexpected schema: {payload.get('schema')!r}")

    known_ids = {n["id"] for n in payload["nodes"]}
    entry_ids = {n["id"] for n in payload["nodes"] if n["layer"] == "road"}
    entry_road = payload["corridor"].get("entry_road")
    if entry_road not in entry_ids:
        raise ProvenanceError(f"entry_road {entry_road!r} is not a road node")

    for kind, items in (("node", payload["nodes"]), ("edge", payload["edges"])):
        for item in items:
            label = item.get("id") or f"{item.get('source')}->{item.get('target')}"
            attrs = item.get("attributes", {})
            classes = item.get("provenance", {})
            for key in attrs:
                cls = classes.get(key)
                if cls not in PROVENANCE_CLASSES:
                    raise ProvenanceError(
                        f"{kind} {label!r}: attribute {key!r} is not labelled "
                        f"with a provenance class (got {cls!r})"
                    )
            extra = set(classes) - set(attrs)
            if extra:
                raise ProvenanceError(
                    f"{kind} {label!r}: provenance for unknown attribute(s) {sorted(extra)}"
                )

    for edge in payload["edges"]:
        for endpoint in (edge["source"], edge["target"]):
            if endpoint not in known_ids:
                raise ProvenanceError(f"edge endpoint {endpoint!r} is not a declared node")


def load_corridor(path: Optional[Path] = None) -> nx.Graph:
    """Return the corridor as a layered ``networkx.Graph``.

    The result is ready for ``hazard_model.network_from_graph``: node/edge
    attributes are flattened exactly as the fixture builds them, and the entry
    road is marked with ``entry=True``. Per-attribute provenance is preserved
    under ``graph.graph["provenance"]`` (node id -> {attribute: class}) and
    ``graph.graph["edge_provenance"]``.
    """
    payload = _read_payload(path)
    validate(payload)

    graph = nx.Graph()
    graph.graph["name"] = payload["corridor"]["name"]
    graph.graph["city"] = payload["corridor"]["city"]
    graph.graph["entry_road"] = payload["corridor"]["entry_road"]
    graph.graph["schema"] = payload["schema"]

    node_provenance: Dict[str, Dict[str, str]] = {}
    for node in payload["nodes"]:
        attrs = dict(node["attributes"])
        attrs["layer"] = node["layer"]
        graph.add_node(node["id"], **attrs)
        node_provenance[node["id"]] = {"layer": "SYNTHETIC_ASSET", **dict(node["provenance"])}

    edge_provenance: Dict[str, Dict[str, str]] = {}
    for edge in payload["edges"]:
        graph.add_edge(edge["source"], edge["target"], **edge["attributes"])
        edge_provenance[f"{edge['source']}->{edge['target']}"] = dict(edge["provenance"])

    graph.graph["provenance"] = node_provenance
    graph.graph["edge_provenance"] = edge_provenance
    return graph


def load_network(path: Optional[Path] = None):
    """Return the corridor as a ``hazard_model.Network`` routing catalogue.

    Thin convenience wrapper around :func:`load_corridor`. It imports the
    simulation engine lazily so this module can still be used on its own (for
    plotting, inspection, or tests) without the engine on the path.
    """
    import sys

    engine_dir = GEOSPATIAL_DIR.parent / "simulation-engine"
    if str(engine_dir) not in sys.path:
        sys.path.insert(0, str(engine_dir))

    from src.hazard_model import network_from_graph  # type: ignore

    return network_from_graph(load_corridor(path))


def validate_upgrades(catalogue: Dict[str, Any], corridor: Dict[str, Any]) -> None:
    """Check the upgrade catalogue against the corridor it claims to improve."""
    nodes = {n["id"]: n for n in corridor["nodes"]}
    seen: set = set()
    for item in catalogue.get("upgrades", []):
        upgrade_id = item.get("id")
        if not upgrade_id or upgrade_id in seen:
            raise ProvenanceError(f"upgrade id missing or repeated: {upgrade_id!r}")
        seen.add(upgrade_id)
        node = nodes.get(item.get("node"))
        if node is None:
            raise ProvenanceError(f"{upgrade_id}: unknown node {item.get('node')!r}")
        if node["attributes"].get("upgrade") != upgrade_id:
            raise ProvenanceError(f"{upgrade_id}: node {node['id']!r} does not name this upgrade")
        costs = [item.get(key) for key in ("cost_low_inr", "cost_base_inr", "cost_high_inr")]
        for cost in costs:
            if isinstance(cost, bool) or not isinstance(cost, (int, float)) or cost < 0:
                raise ProvenanceError(
                    f"{upgrade_id}: cost_low_inr, cost_base_inr and cost_high_inr "
                    "must be non-negative numbers")
        if not costs[0] <= costs[1] <= costs[2]:
            raise ProvenanceError(f"{upgrade_id}: costs must satisfy low <= base <= high")
        if item.get("cost_provenance") not in PROVENANCE_CLASSES:
            raise ProvenanceError(f"{upgrade_id}: cost has no provenance class")
        if not str(item.get("cost_basis") or "").strip():
            raise ProvenanceError(f"{upgrade_id}: cost_basis must say where the figure comes from")


def load_upgrades(path: Optional[Path] = None, corridor_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load the upgrade catalogue (``upgrades.json``) and validate it."""
    source = Path(path) if path else GEOSPATIAL_DIR / "upgrades.json"
    catalogue = json.loads(source.read_text(encoding="utf-8"))
    validate_upgrades(catalogue, _read_payload(corridor_path))
    return catalogue


__all__ = [
    "DATA_FILE",
    "GEOSPATIAL_DIR",
    "PROVENANCE_CLASSES",
    "ProvenanceError",
    "load_corridor",
    "load_network",
    "load_upgrades",
    "validate",
    "validate_upgrades",
]
