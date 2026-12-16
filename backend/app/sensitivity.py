"""Vary assumed thresholds and costs by 25% and see whether the choice changes."""

from __future__ import annotations

from .context import build_context
from .optimiser import select_upgrades

CHANGES = (-0.25, 0.25)
_UPPER = {"debris_capacity_reduction": 1.0, "wind_gust_limit_kmh": 250.0,
          "road_overflow_m3": 10000.0, "heat_stress_c": 80.0, "heat_failure_c": 80.0}
#: thresholds that matter only when their hazard is active
_THRESHOLD_HAZARDS = (
    ("road_overflow_m3", "rainfall"), ("heat_stress_c", "heat"), ("heat_failure_c", "heat"),
    ("wind_gust_limit_kmh", "wind"), ("debris_capacity_reduction", "wind"))


def _plan(context, options, budget):
    """Selected plan and the strategy ranking for one variant."""
    selection = select_upgrades(context.graph, context.scenario.rain, options, budget, context.evaluator)
    ranking = [s["key"] for s in sorted(selection.strategies, key=lambda s: s["service_loss_after"])]
    return sorted(selection.upgrade_ids), ranking


def run_sensitivity(request: dict) -> dict:
    """``request`` is an already validated simulate request; chosen upgrades are ignored."""
    request = {key: value for key, value in request.items() if key != "upgrade_ids"}
    context = build_context(request)
    upgrades = context.dataset.upgrades
    budget = request["budget_inr"]
    plan, ranking = _plan(context, upgrades, budget)
    rows = []

    def record(parameter, change, value, variant, options):
        new_plan, new_ranking = _plan(variant, options, budget)
        rows.append({"parameter": parameter, "change_percent": round(change * 100),
                     "value": round(value, 4) if value is not None else None,
                     "upgrade_ids": new_plan, "service_loss_after": variant.evaluator(set(new_plan)),
                     "selection_changed": new_plan != plan, "ranking_changed": new_ranking != ranking})

    active = context.scenario.active_hazards()
    for name, hazard in _THRESHOLD_HAZARDS:
        if hazard not in active:
            continue
        for change in CHANGES:
            value = min(context.thresholds[name] * (1 + change), _UPPER[name])
            thresholds = {**context.thresholds, name: value}
            if thresholds["heat_stress_c"] < thresholds["heat_failure_c"]:
                record(name, change, value,
                       build_context({**request, "thresholds": thresholds}), upgrades)

    # costs do not change any modelled loss, so the cached plan scores are reused
    for target in (None, *range(len(upgrades))) if upgrades else ():
        for change in CHANGES:
            options = tuple(
                (uid, asset, label, cost * (1 + change) if target in (None, i) else cost)
                for i, (uid, asset, label, cost) in enumerate(upgrades))
            name = "all upgrade costs" if target is None else f"cost of {upgrades[target][0]}"
            value = None if target is None else options[target][3]
            record(name, change, value, context, options)

    return {
        "upgrade_ids": plan,
        "service_loss_after": context.evaluator(set(plan)),
        "strategy_ranking": ranking,
        "variations": rows,
        "variation_percent": 25,
        "stable": not any(row["selection_changed"] for row in rows),
        "provenance": "MODELLED_OUTPUT",
        "note": "Thresholds and costs are assumptions; this shows how much the choice depends on them.",
    }
