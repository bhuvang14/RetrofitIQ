"""Upgrade optimiser for the cascade engine.

The optimiser tests every upgrade combination whose total cost fits a budget
and returns the combination with the least service loss from
``cascade_engine.evaluate``.  An ``Upgrade`` names one or more graph nodes it
protects.  Applying a plan copies the graph and tags each target node with the
``upgrade`` attribute, so the cascade engine's normal upgrade handling applies.

Comparison rules
----------------
Both greedy plans walk a fixed order once.  An upgrade is added when its cost
fits in the remaining budget.  If it does not fit, the rule skips it and
continues to the next upgrade.  It never removes an upgrade it already chose.

* ``cheapest_first``: order by ascending cost, then upgrade name.
* ``highest_direct_risk_first``: order by descending direct risk, then lower
  cost, then upgrade name.  Direct risk of an upgrade is the sum of
  ``cascade_scores`` of its target nodes.  ``cascade_scores`` is
  hazard-independent: it measures the service loss when that node alone fails.
"""

from __future__ import annotations

import copy
import itertools
import math
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from src import config
from src.cascade_engine import cascade_scores, evaluate

__all__ = [
    "Upgrade",
    "PlanResult",
    "StrategyComparison",
    "apply_upgrades",
    "optimise_upgrades",
    "greedy_benefit_per_cost",
    "best_plan",
    "cheapest_first",
    "highest_direct_risk_first",
    "compare_strategies",
    "benefit_per_rupee",
]

#: ``evaluator(upgrade_names) -> service loss``; lets a caller score plans under
#: a wider hazard mix, on a graph that already names its upgrades.
Evaluator = Callable[[set], float]

_EPS = 1e-9


@dataclass(frozen=True)
class Upgrade:
    """One candidate upgrade: its name, cost and the nodes it protects."""

    name: str
    cost: float
    targets: Tuple[str, ...] = ()
    #: works alongside other upgrades on the same node (a nature-based measure
    #: held in the node's ``measures``), so it does not harden or tag the node
    additive: bool = False


@dataclass(frozen=True)
class PlanResult:
    """The outcome of one upgrade plan."""

    upgrades: Tuple[str, ...]
    cost: float
    service_loss: float


@dataclass(frozen=True)
class StrategyComparison:
    """The optimal plan next to the two greedy plans."""

    optimum: PlanResult
    cheapest_first: PlanResult
    highest_direct_risk_first: PlanResult
    #: service loss with no upgrades, the reference for benefit
    baseline_service_loss: float = 0.0
    #: how ``optimum`` was found: ``"exact"`` or ``"greedy"``
    method: str = "exact"


def apply_upgrades(graph: Any, upgrades: Iterable[Upgrade]) -> Any:
    """Return a copy of ``graph`` with each upgrade tagged on its targets."""
    tagged = copy.deepcopy(graph)
    for upgrade in upgrades:
        for target in upgrade.targets:
            if not tagged.has_node(target):
                raise ValueError(f"upgrade {upgrade.name!r} targets unknown node {target!r}")
            if not upgrade.additive:
                tagged.nodes[target]["upgrade"] = upgrade.name
    return tagged


def _validate_catalogue(upgrades: Sequence[Upgrade]) -> None:
    names = [u.name for u in upgrades]
    if len(names) != len(set(names)):
        raise ValueError("upgrade names must be unique")
    for upgrade in upgrades:
        if not math.isfinite(upgrade.cost) or upgrade.cost < 0:
            raise ValueError(f"upgrade {upgrade.name!r} needs a finite, non-negative cost")
    seen_targets: Dict[str, str] = {}
    for upgrade in upgrades:
        for target in () if upgrade.additive else upgrade.targets:
            if target in seen_targets:
                raise ValueError(
                    f"node {target!r} is targeted by both {seen_targets[target]!r} "
                    f"and {upgrade.name!r}"
                )
            seen_targets[target] = upgrade.name


def _check_budget(budget: float) -> None:
    if not budget >= 0:  # also rejects NaN, which would leave no affordable plan
        raise ValueError("budget must be non-negative")


def benefit_per_rupee(baseline_loss: float, plan: PlanResult) -> float:
    """Service loss avoided per rupee spent; zero for a plan that costs nothing."""
    return (baseline_loss - plan.service_loss) / plan.cost if plan.cost > 0 else 0.0


def _evaluate_plan(graph: Any, hazard: Any, plan: Sequence[Upgrade],
                   evaluator: Optional[Evaluator] = None) -> PlanResult:
    """Evaluate a plan through the cascade engine in a copied graph."""
    names = {u.name for u in plan}
    if evaluator is None:
        service_loss = float(evaluate(apply_upgrades(graph, plan), hazard, upgrades=names).service_loss)
    else:
        service_loss = float(evaluator(names))
    return PlanResult(
        upgrades=tuple(sorted(names)),
        cost=float(sum(u.cost for u in plan)),
        service_loss=service_loss,
    )


def _fits(cost: float, budget: float) -> bool:
    return cost <= budget + _EPS


def _greedy(graph: Any, hazard: Any, ordered: Sequence[Upgrade], budget: float,
            evaluator: Optional[Evaluator] = None) -> PlanResult:
    """Add upgrades in the given order while each one fits the budget."""
    chosen: List[Upgrade] = []
    spent = 0.0
    for upgrade in ordered:
        if _fits(spent + upgrade.cost, budget):
            chosen.append(upgrade)
            spent += upgrade.cost
    return _evaluate_plan(graph, hazard, chosen, evaluator)


def optimise_upgrades(
    graph: Any,
    hazard: Any,
    upgrades: Sequence[Upgrade],
    budget: float,
    evaluator: Optional[Evaluator] = None,
) -> PlanResult:
    """Test every combination within ``budget`` and return the least-loss plan.

    Ties break on lower cost, then lexicographic upgrade names.
    """
    _check_budget(budget)
    catalogue = list(upgrades)
    _validate_catalogue(catalogue)

    best: Optional[PlanResult] = None
    best_key: Optional[Tuple[float, float, Tuple[str, ...]]] = None

    for size in range(len(catalogue) + 1):
        for combo in itertools.combinations(catalogue, size):
            if not _fits(sum(u.cost for u in combo), budget):
                continue
            result = _evaluate_plan(graph, hazard, combo, evaluator)
            key = (round(result.service_loss, 9), round(result.cost, 9), result.upgrades)
            if best_key is None or key < best_key:
                best, best_key = result, key

    assert best is not None  # the empty plan is always within a non-negative budget
    return best


def greedy_benefit_per_cost(
    graph: Any,
    hazard: Any,
    upgrades: Sequence[Upgrade],
    budget: float,
    evaluator: Optional[Evaluator] = None,
) -> PlanResult:
    """Heuristic for catalogues too large to search exhaustively.

    Repeatedly adds whatever avoids the most service loss per rupee.  When no
    single upgrade helps, pairs are tried, since two may only work together.
    Upgrades that turn out not to matter are dropped, and the result is kept
    only if no single affordable upgrade does better.  It is not guaranteed to
    find the best plan.
    """
    _check_budget(budget)
    catalogue = sorted(upgrades, key=lambda u: u.name)
    _validate_catalogue(catalogue)

    def score(plan: Sequence[Upgrade]) -> PlanResult:
        return _evaluate_plan(graph, hazard, plan, evaluator)

    def key(plan: PlanResult) -> Tuple[float, float, Tuple[str, ...]]:
        return (round(plan.service_loss, 9), round(plan.cost, 9), plan.upgrades)

    chosen: list = []
    current = score(chosen)
    while True:
        spare = [u for u in catalogue if u not in chosen]
        best = None
        for size in (1, 2):
            for extra in itertools.combinations(spare, size):
                cost = sum(u.cost for u in extra)
                if not _fits(current.cost + cost, budget):
                    continue
                result = score(chosen + list(extra))
                gain = current.service_loss - result.service_loss
                if gain <= _EPS:
                    continue
                rank = (-(gain / cost if cost > 0 else math.inf), key(result))
                if best is None or rank < best[0]:
                    best = (rank, extra, result)
            if best:
                break
        if best is None:
            break
        chosen += list(best[1])
        current = best[2]

    for upgrade in sorted(chosen, key=lambda u: (-u.cost, u.name)):
        without = [u for u in chosen if u != upgrade]
        result = score(without)
        if result.service_loss <= current.service_loss + _EPS:
            chosen, current = without, result

    singles = [score([u]) for u in catalogue if _fits(u.cost, budget)]
    return min([current, score([])] + singles, key=key)


def best_plan(
    graph: Any,
    hazard: Any,
    upgrades: Sequence[Upgrade],
    budget: float,
    evaluator: Optional[Evaluator] = None,
    max_exact: Optional[int] = None,
) -> Tuple[PlanResult, str]:
    """The exact optimum when the catalogue is small enough, else the greedy plan."""
    catalogue = list(upgrades)
    if max_exact is None:
        max_exact = config.MAX_EXACT_UPGRADES
    if len(catalogue) <= max_exact:
        return optimise_upgrades(graph, hazard, catalogue, budget, evaluator), "exact"
    return greedy_benefit_per_cost(graph, hazard, catalogue, budget, evaluator), "greedy"


def cheapest_first(
    graph: Any,
    hazard: Any,
    upgrades: Sequence[Upgrade],
    budget: float,
    evaluator: Optional[Evaluator] = None,
) -> PlanResult:
    """Greedy plan in ascending cost order, then upgrade name."""
    _check_budget(budget)
    catalogue = list(upgrades)
    _validate_catalogue(catalogue)
    ordered = sorted(catalogue, key=lambda u: (u.cost, u.name))
    return _greedy(graph, hazard, ordered, budget, evaluator)


def highest_direct_risk_first(
    graph: Any,
    hazard: Any,
    upgrades: Sequence[Upgrade],
    budget: float,
    evaluator: Optional[Evaluator] = None,
) -> PlanResult:
    """Greedy plan in descending direct-risk order.

    Direct risk is the sum of ``cascade_scores`` for the upgrade's targets.
    Ties break on lower cost, then upgrade name.
    """
    _check_budget(budget)
    catalogue = list(upgrades)
    _validate_catalogue(catalogue)
    scores = cascade_scores(graph, hazard)
    risk = {
        u.name: float(sum(scores.get(str(target), 0.0) for target in u.targets))
        for u in catalogue
    }
    ordered = sorted(catalogue, key=lambda u: (-risk[u.name], u.cost, u.name))
    return _greedy(graph, hazard, ordered, budget, evaluator)


def compare_strategies(
    graph: Any,
    hazard: Any,
    upgrades: Sequence[Upgrade],
    budget: float,
    evaluator: Optional[Evaluator] = None,
) -> StrategyComparison:
    """Run the optimiser and both simple rules on the same inputs.

    ``hazard`` also feeds the direct-risk ranking, so it must be a rainfall
    hazard even when ``evaluator`` scores plans under a wider scenario.
    """
    catalog = list(upgrades)
    optimum, method = best_plan(graph, hazard, catalog, budget, evaluator)
    return StrategyComparison(
        method=method,
        optimum=optimum,
        cheapest_first=cheapest_first(graph, hazard, catalog, budget, evaluator),
        highest_direct_risk_first=highest_direct_risk_first(graph, hazard, catalog, budget, evaluator),
        baseline_service_loss=_evaluate_plan(graph, hazard, [], evaluator).service_loss,
    )
