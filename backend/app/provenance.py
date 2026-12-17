"""How much of a network's input data is assumed rather than sourced."""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, Iterable, Optional

ASSUMED = "USER_ASSUMPTION"


def summarise(counts: Dict[str, int]) -> Dict[str, Any]:
    total = sum(counts.values())
    return {
        "counts": {label: counts[label] for label in sorted(counts) if counts[label]},
        "total_values": total,
        "user_assumption_share": round(counts.get(ASSUMED, 0) / total, 4) if total else None,
    }


def of_labels(items: Iterable[Dict[str, str]]) -> Dict[str, Any]:
    """Summary of ``{attribute: class}`` mappings, one per node or edge."""
    counts: Counter = Counter()
    for labels in items:
        counts.update(labels.values())
    return summarise(counts)


def of_graph(graph: Any) -> Optional[Dict[str, Any]]:
    """Summary for a loaded corridor graph; ``None`` when the graph carries no labels."""
    nodes = graph.graph.get("provenance")
    if nodes is None:
        return None
    # the loader labels each node's layer itself; that is not an input value
    node_labels = ({k: v for k, v in labels.items() if k != "layer"} for labels in nodes.values())
    return of_labels([*node_labels, *graph.graph.get("edge_provenance", {}).values()])
