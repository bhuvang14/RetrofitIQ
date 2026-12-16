"""Automatic upgrade selection, done by the engine's optimiser (``src.adaptation_sim``).

This module only converts to and from the API's terms.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, Set, Tuple

from .engine import adaptation_sim

METHOD = "ADAPTATION_SIM_EXHAUSTIVE"


@dataclass(frozen=True)
class Selection:
    upgrade_ids: Set[str]
    method: str
    reasons: Dict[str, str]


def select_upgrades(graph: Any, hazard: Any, options: Iterable[Tuple[str, str, str, float]],
                    budget: float) -> Selection:
    """``options`` are (upgrade id, target node, label, cost).

    The optimiser takes the least service loss, then the lower cost.
    """
    catalogue = [adaptation_sim.Upgrade(uid, cost, (target,)) for uid, target, _label, cost in options]
    chosen = set(adaptation_sim.optimise_upgrades(graph, hazard, catalogue, budget).upgrades)

    reasons = {}
    for upgrade in catalogue:
        if upgrade.name in chosen:
            reasons[upgrade.name] = "In the plan with the least service loss"
        elif upgrade.cost > budget:
            reasons[upgrade.name] = "Costs more than the whole budget"
        else:
            reasons[upgrade.name] = "Not in the optimiser's plan"
    return Selection(chosen, METHOD, reasons)
