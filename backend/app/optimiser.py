"""Stand-in for the adaptation optimiser.

To plug in the real one, replace ``select_upgrades`` and keep its signature.
This version tries every affordable combination, which only suits a handful of
options.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Callable, Dict, Sequence, Set, Tuple

METHOD = "PLACEHOLDER_EXHAUSTIVE_SEARCH"


@dataclass(frozen=True)
class Selection:
    upgrade_ids: Set[str]
    method: str
    reasons: Dict[str, str]


def select_upgrades(
    costs: Dict[str, float],
    budget: float,
    score: Callable[[Set[str]], Tuple[float, ...]],
) -> Selection:
    """Pick the affordable set with the lowest score; equal scores go to the cheaper set.

    ``score`` runs the engine for a set of upgrade ids; lower is better.
    """
    ids: Sequence[str] = sorted(costs)
    affordable = (
        set(chosen)
        for size in range(len(ids) + 1)
        for chosen in combinations(ids, size)
        if sum(costs[i] for i in chosen) <= budget
    )
    best = min(affordable, key=lambda s: (*score(s), sum(costs[i] for i in s), sorted(s)))

    reasons = {}
    for upgrade_id in ids:
        if upgrade_id in best:
            reasons[upgrade_id] = "Part of the best affordable combination"
        elif costs[upgrade_id] > budget:
            reasons[upgrade_id] = "Costs more than the whole budget"
        else:
            reasons[upgrade_id] = "Not part of the best affordable combination"
    return Selection(best, METHOD, reasons)
