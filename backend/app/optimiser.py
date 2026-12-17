"""Upgrade selection, done by the engine's optimiser (``src.adaptation_sim``).

This module only converts to and from the API's terms.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, Optional, Set, Tuple

from .engine import adaptation_sim

METHOD = "ADAPTATION_SIM_EXHAUSTIVE"
#: used above ``config.MAX_EXACT_UPGRADES`` candidates; not guaranteed optimal
GREEDY_METHOD = "ADAPTATION_SIM_GREEDY"

STRATEGIES = (
    ("exact_best", "optimum", "Exact best (every affordable combination)"),
    ("highest_risk_first", "highest_direct_risk_first", "Highest direct risk first"),
    ("cheapest_first", "cheapest_first", "Cheapest first"),
)


@dataclass(frozen=True)
class Selection:
    upgrade_ids: Set[str]
    method: str
    reasons: Dict[str, str]
    #: the three strategies on identical inputs, for comparison
    strategies: tuple = ()
    #: how the optimiser searched, even when the user chose the upgrades
    optimiser_method: str = "ADAPTATION_SIM_EXHAUSTIVE"


def select_upgrades(graph: Any, hazard: Any, options: Iterable[Tuple[str, str, str, float]],
                    budget: float, evaluator: Optional[Callable[[set], float]] = None) -> Selection:
    """``options`` are (upgrade id, target node, label, cost).

    The optimiser takes the least service loss, then the lower cost.
    ``evaluator`` scores a plan under a compound scenario; rainfall alone otherwise.
    """
    catalogue = [
        # a nature-based measure sits in its node's ``measures`` and can join any other upgrade
        adaptation_sim.Upgrade(uid, cost, (target,),
                               additive=uid in graph.nodes[target].get("measures", {}))
        for uid, target, _label, cost in options]
    plans = adaptation_sim.compare_strategies(graph, hazard, catalogue, budget, evaluator)
    chosen = set(plans.optimum.upgrades)

    reasons = {}
    for upgrade in catalogue:
        if upgrade.name in chosen:
            reasons[upgrade.name] = "In the plan with the least service loss"
        elif upgrade.cost > budget:
            reasons[upgrade.name] = "Costs more than the whole budget"
        else:
            reasons[upgrade.name] = "Not in the optimiser's plan"

    base = plans.baseline_service_loss
    exact = plans.method == "exact"
    strategies = []
    for key, attribute, label in STRATEGIES:
        if key == "exact_best" and not exact:
            label = "Best found (greedy benefit per rupee, not guaranteed optimal)"
        plan = getattr(plans, attribute)
        strategies.append({
            "key": key,
            "label": label,
            "upgrade_ids": list(plan.upgrades),
            "cost_inr": plan.cost,
            "service_loss_baseline": base,
            "service_loss_after": plan.service_loss,
            "benefit": base - plan.service_loss,
            "benefit_per_lakh_inr": round(adaptation_sim.benefit_per_rupee(base, plan) * 100_000, 4),
        })
    method = METHOD if exact else GREEDY_METHOD
    return Selection(chosen, method, reasons, tuple(strategies), method)
