"""Precomputed network topology, so single-failure scoring is mostly lookups.

Topology depends only on the network, not on a storm or on the upgrades chosen,
so it can be computed once per dataset.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Set, Tuple

import networkx as nx


@dataclass(frozen=True)
class Topology:
    """How the passable network hangs off its entry point."""

    entry: Any
    #: node -> neighbours along passable (non-dependency) edges
    neighbours: Dict[Any, Tuple[Any, ...]]
    #: nodes reachable from the entry when nothing is blocked
    reachable: FrozenSet[Any]
    #: node -> the node every route to it must pass just before (the dominator tree)
    parent: Dict[Any, Any]
    children: Dict[Any, Tuple[Any, ...]]

    def cut_off_by(self, node: Any) -> Set[Any]:
        """Nodes that lose every route from the entry when ``node`` is blocked.

        A blocked node keeps no edges, so it is itself cut off; a blocked entry
        leaves only itself.
        """
        if node == self.entry:
            return set(self.reachable) - {node}
        if node not in self.reachable:
            return set()
        found, stack = set(), [node]
        while stack:
            current = stack.pop()
            found.add(current)
            stack.extend(self.children.get(current, ()))
        return found

    def reachable_without(self, blocked: Iterable[Any]) -> Set[Any]:
        """Nodes still reachable when several nodes are blocked at once."""
        blocked = set(blocked)
        seen = {self.entry}
        if self.entry in blocked:
            return seen
        queue = deque([self.entry])
        while queue:
            for other in self.neighbours.get(queue.popleft(), ()):
                if other not in seen and other not in blocked:
                    seen.add(other)
                    queue.append(other)
        return seen


def build(entry: Any, nodes: Iterable[Any], segments: Iterable[Tuple[Any, Any]]) -> Optional[Topology]:
    """Topology of the passable ``segments``, or ``None`` without a usable entry."""
    neighbours: Dict[Any, List[Any]] = {node: [] for node in nodes}
    if entry is None or entry not in neighbours:
        return None
    for a, b in segments:
        if a != b:
            neighbours[a].append(b)
            neighbours[b].append(a)

    # an undirected route network is a directed one with both directions
    directed = nx.DiGraph()
    directed.add_node(entry)
    directed.add_edges_from((a, b) for a, others in neighbours.items() for b in others)
    parent = {node: up for node, up in nx.immediate_dominators(directed, entry).items() if node != entry}
    children: Dict[Any, List[Any]] = {}
    for node, up in parent.items():
        children.setdefault(up, []).append(node)
    return Topology(
        entry=entry,
        neighbours={node: tuple(others) for node, others in neighbours.items()},
        reachable=frozenset(parent) | {entry},
        parent=parent,
        children={node: tuple(found) for node, found in children.items()},
    )
