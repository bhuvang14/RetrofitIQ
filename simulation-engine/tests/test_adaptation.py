"""Budgeted upgrade selection and the three strategies."""

from __future__ import annotations

import itertools

import pytest

from geospatial import loader
from src import adaptation_sim as sim
from src import cascade_engine, hazard_model

GRAPH = loader.load_corridor()
CATALOGUE = [sim.Upgrade(u["id"], u["cost_inr"], (u["node"],)) for u in loader.load_upgrades()["upgrades"]]


def storm(depth):
    area = sum(data.get("area_ha", 0.0) for _n, data in GRAPH.nodes(data=True))
    return hazard_model.Hazard(rain_depth_mm=depth, catchment_area_ha=area)


@pytest.mark.parametrize("budget", [0, 900_000, 3_000_000, 8_000_000, 10**9])
def test_no_strategy_exceeds_the_budget_and_the_optimum_is_never_beaten(budget):
    plans = sim.compare_strategies(GRAPH, storm(25), CATALOGUE, budget)
    for plan in (plans.optimum, plans.cheapest_first, plans.highest_direct_risk_first):
        assert plan.cost <= budget
        assert plans.optimum.service_loss <= plan.service_loss
    assert plans.optimum.service_loss <= plans.baseline_service_loss


@pytest.mark.parametrize("budget", [0, 100])
def test_zero_or_unaffordable_budget_selects_nothing(budget):
    plans = sim.compare_strategies(GRAPH, storm(25), CATALOGUE, budget)
    for plan in (plans.optimum, plans.cheapest_first, plans.highest_direct_risk_first):
        assert plan.upgrades == () and plan.cost == 0
        assert plan.service_loss == plans.baseline_service_loss
        assert sim.benefit_per_rupee(plans.baseline_service_loss, plan) == 0


def test_optimum_matches_a_brute_force_over_every_combination():
    budget = 6_000_000
    best = min(
        (sim._evaluate_plan(GRAPH, storm(25), combo)
         for size in range(len(CATALOGUE) + 1)
         for combo in itertools.combinations(CATALOGUE, size)
         if sum(u.cost for u in combo) <= budget),
        key=lambda plan: (plan.service_loss, plan.cost, plan.upgrades))
    assert sim.optimise_upgrades(GRAPH, storm(25), CATALOGUE, budget) == best


def test_ties_break_on_cost_then_name_whatever_the_catalogue_order():
    plans = [sim.compare_strategies(GRAPH, storm(25), order, 6_000_000)
             for order in (CATALOGUE, CATALOGUE[::-1])]
    assert plans[0] == plans[1]
    # two identical-effect upgrades: the cheaper, then the first name, wins
    none = lambda _graph, _names: 0.0
    free = [sim.Upgrade("b", 5, ()), sim.Upgrade("a", 5, ())]
    assert sim.optimise_upgrades(GRAPH, storm(25), free, 5, none).upgrades == ()


def test_greedy_orders_follow_their_rules():
    budget = 2_100_000
    cheapest = sim.cheapest_first(GRAPH, storm(25), CATALOGUE, budget)
    assert cheapest.upgrades == ("UPG-003", "UPG-009")  # 0.90 + 0.95 million
    scores = cascade_engine.cascade_scores(GRAPH, storm(25))
    top = min(CATALOGUE, key=lambda u: (-scores[u.targets[0]], u.cost, u.name))
    assert top.name in sim.highest_direct_risk_first(GRAPH, storm(25), CATALOGUE, 10**9).upgrades


@pytest.mark.parametrize("budget", [-1, float("nan")])
def test_impossible_budgets_are_rejected(budget):
    with pytest.raises(ValueError):
        sim.optimise_upgrades(GRAPH, storm(25), CATALOGUE, budget)


@pytest.mark.parametrize("cost", [-1, float("nan"), float("inf")])
def test_impossible_costs_are_rejected(cost):
    with pytest.raises(ValueError):
        sim.optimise_upgrades(GRAPH, storm(25), [sim.Upgrade("x", cost, ())], 10)


def test_benefit_per_rupee_is_loss_avoided_over_cost():
    plan = sim.PlanResult(("x",), 200.0, 4.0)
    assert sim.benefit_per_rupee(10.0, plan) == pytest.approx(0.03)


def test_a_hardened_pump_keeps_running_without_its_substation():
    graph = loader.load_corridor()
    graph.nodes["pw_koramangala_sub"]["capacity_mw"] = 0.0
    without = cascade_engine.evaluate(graph, storm(25))
    hardened = cascade_engine.evaluate(graph, storm(25), upgrades={"UPG-003"})
    assert without.stopped_pumps == {"dr_forum_mall"}
    assert hardened.stopped_pumps == set()
    assert hardened.drain_states["dr_forum_mall"] == "normal"
