"""Tests for the exhaustive upgrade optimiser and its greedy comparisons."""

from __future__ import annotations

import pytest

from src.adaptation_sim import (
    Upgrade,
    apply_upgrades,
    cheapest_first,
    compare_strategies,
    highest_direct_risk_first,
    optimise_upgrades,
)
from src.hazard_model import Hazard
from tests.network_fixture import base_graph, graph_with_empty_roads, graph_with_power_failure

STORM = Hazard(rain_depth_mm=25.0)

# On graph_with_empty_roads only the clinic (priority 8) is lost, and clearing
# the outlet drain D3 restores service.  D1 is already widened and P1 stays
# normal, so upgrades on those nodes do not reduce loss.
# Direct risk: D1 = 18, P1 = 18, D3 = 8.
UPGRADES = (
    Upgrade("clear_d1", 10.0, ("D1",)),
    Upgrade("harden_p1", 20.0, ("P1",)),
    Upgrade("clear_d3", 40.0, ("D3",)),
)


def test_optimiser_finds_the_least_loss_combination_within_budget():
    best = optimise_upgrades(graph_with_empty_roads(), STORM, UPGRADES, budget=40.0)
    assert best.upgrades == ("clear_d3",)
    assert best.cost == pytest.approx(40.0)
    assert best.service_loss == pytest.approx(0.0)


def test_optimiser_respects_the_budget():
    # clear_d3 costs 40, so it is not allowed.  The empty plan has the same
    # loss (8) as the affordable upgrades and costs less, so it wins the tie.
    best = optimise_upgrades(graph_with_empty_roads(), STORM, UPGRADES, budget=39.0)
    assert best.upgrades == ()
    assert best.cost == 0.0
    assert best.service_loss == pytest.approx(8.0)


def test_optimiser_returns_empty_plan_when_nothing_fits():
    best = optimise_upgrades(graph_with_empty_roads(), STORM, UPGRADES, budget=0.0)
    assert best.upgrades == ()
    assert best.cost == 0.0
    assert best.service_loss == pytest.approx(8.0)


def test_optimiser_prefers_lower_cost_when_loss_ties():
    upgrades = (
        Upgrade("harden_p1", 10.0, ("P1",)),
        Upgrade("clear_d3", 10.0, ("D3",)),
    )
    best = optimise_upgrades(graph_with_power_failure(), STORM, upgrades, budget=20.0)
    # harden_p1 alone restores both facilities to loss 0, so the extra
    # clear_d3 would add cost with no benefit.
    assert best.upgrades == ("harden_p1",)
    assert best.cost == pytest.approx(10.0)
    assert best.service_loss == pytest.approx(0.0)


def test_cheapest_first_greedy_order_and_skipped_oversized_item():
    # Ascending cost tries clear_d1 (10), then harden_p1 (20), then skips
    # clear_d3 (40) because only 10 remains.
    plan = cheapest_first(graph_with_empty_roads(), STORM, UPGRADES, budget=40.0)
    assert plan.upgrades == ("clear_d1", "harden_p1")
    assert plan.cost == pytest.approx(30.0)
    assert plan.service_loss == pytest.approx(8.0)


def test_highest_direct_risk_first_greedy_order():
    # Direct risk: clear_d1 (18) and harden_p1 (18) tie, so lower cost comes
    # first; clear_d3 (risk 8, cost 40) does not fit in the remaining budget.
    plan = highest_direct_risk_first(graph_with_empty_roads(), STORM, UPGRADES, budget=40.0)
    assert plan.upgrades == ("clear_d1", "harden_p1")
    assert plan.cost == pytest.approx(30.0)
    assert plan.service_loss == pytest.approx(8.0)


def test_compare_strategies_returns_optimum_and_both_greedy_plans():
    comparison = compare_strategies(graph_with_empty_roads(), STORM, UPGRADES, budget=40.0)
    assert comparison.optimum.upgrades == ("clear_d3",)
    assert comparison.optimum.service_loss == pytest.approx(0.0)
    assert comparison.cheapest_first.upgrades == ("clear_d1", "harden_p1")
    assert comparison.cheapest_first.service_loss == pytest.approx(8.0)
    assert comparison.highest_direct_risk_first.upgrades == ("clear_d1", "harden_p1")
    assert comparison.highest_direct_risk_first.service_loss == pytest.approx(8.0)


def test_optimiser_does_not_mutate_the_input_graph():
    graph = graph_with_empty_roads()
    before_nodes = {n: dict(d) for n, d in graph.nodes(data=True)}
    before_edges = sorted((str(u), str(v)) for u, v in graph.edges())

    optimise_upgrades(graph, STORM, UPGRADES, budget=40.0)
    assert {n: dict(d) for n, d in graph.nodes(data=True)} == before_nodes
    assert sorted((str(u), str(v)) for u, v in graph.edges()) == before_edges


def test_healthy_network_needs_no_upgrade():
    best = optimise_upgrades(base_graph(), STORM, UPGRADES, budget=100.0)
    assert best.upgrades == ()
    assert best.cost == 0.0
    assert best.service_loss == pytest.approx(0.0)


def test_power_upgrade_restores_both_facilities():
    upgrades = (Upgrade("harden_p1", 50.0, ("P1",)),)
    best = optimise_upgrades(graph_with_power_failure(), STORM, upgrades, budget=50.0)
    assert best.upgrades == ("harden_p1",)
    assert best.cost == pytest.approx(50.0)
    assert best.service_loss == pytest.approx(0.0)


def test_validation_rejects_bad_inputs():
    with pytest.raises(ValueError):
        optimise_upgrades(base_graph(), STORM, UPGRADES, budget=-1.0)
    with pytest.raises(ValueError):
        cheapest_first(base_graph(), STORM, UPGRADES, budget=-1.0)
    with pytest.raises(ValueError):
        optimise_upgrades(
            base_graph(), STORM, (Upgrade("a", 1.0, ("D1",)), Upgrade("a", 2.0, ("D2",))), 5.0
        )
    with pytest.raises(ValueError):
        optimise_upgrades(
            base_graph(), STORM, (Upgrade("a", 1.0, ("D1",)), Upgrade("b", 2.0, ("D1",))), 5.0
        )
    with pytest.raises(ValueError):
        optimise_upgrades(base_graph(), STORM, (Upgrade("a", -1.0, ("D1",)),), 5.0)
    with pytest.raises(ValueError):
        optimise_upgrades(base_graph(), STORM, (Upgrade("a", 1.0, ("missing",)),), 5.0)


def test_apply_upgrades_tags_targets_on_a_copy():
    graph = base_graph()
    tagged = apply_upgrades(graph, [Upgrade("harden_p1", 50.0, ("P1",))])
    assert tagged.nodes["P1"]["upgrade"] == "harden_p1"
    assert "upgrade" not in graph.nodes["P1"]


@pytest.mark.parametrize("budget", [0.0, 9.99, 10.0, 29.99, 30.0, 39.99, 40.0, 100.0])
def test_budget_sweep_respects_budget_and_picks_best_affordable(budget):
    plan = optimise_upgrades(graph_with_empty_roads(), STORM, UPGRADES, budget=budget)
    assert plan.cost <= budget
    if budget < 40.0:
        # No affordable upgrade lowers the loss, so the empty plan wins.
        assert plan.upgrades == ()
        assert plan.cost == 0.0
        assert plan.service_loss == pytest.approx(8.0)
    else:
        assert plan.upgrades == ("clear_d3",)
        assert plan.cost == pytest.approx(40.0)
        assert plan.service_loss == pytest.approx(0.0)


def test_higher_cost_makes_the_fixing_upgrade_unaffordable():
    # Effective upgrade is too costly; the cheaper ineffective upgrade must not
    # replace it just to spend budget.
    upgrades = (
        Upgrade("clear_d1", 10.0, ("D1",)),
        Upgrade("clear_d3", 60.0, ("D3",)),
    )
    best = optimise_upgrades(graph_with_empty_roads(), STORM, upgrades, budget=40.0)
    assert best.upgrades == ()
    assert best.cost == 0.0
    assert best.service_loss == pytest.approx(8.0)


def test_lower_cost_changes_the_choice():
    # clear_d1 costs less but does not cut the loss, so clear_d3 wins once it
    # costs 15 and fits the budget.
    upgrades = (
        Upgrade("clear_d1", 10.0, ("D1",)),
        Upgrade("clear_d3", 15.0, ("D3",)),
    )
    best = optimise_upgrades(graph_with_empty_roads(), STORM, upgrades, budget=15.0)
    assert best.upgrades == ("clear_d3",)
    assert best.cost == pytest.approx(15.0)
    assert best.service_loss == pytest.approx(0.0)


def test_multi_target_upgrade_tags_every_target():
    upgrade = Upgrade("fix_chain", 25.0, ("D1", "D3"))
    tagged = apply_upgrades(graph_with_empty_roads(), [upgrade])
    assert tagged.nodes["D1"]["upgrade"] == "fix_chain"
    assert tagged.nodes["D3"]["upgrade"] == "fix_chain"
    best = optimise_upgrades(graph_with_empty_roads(), STORM, (upgrade,), budget=25.0)
    assert best.upgrades == ("fix_chain",)
    assert best.cost == pytest.approx(25.0)
    assert best.service_loss == pytest.approx(0.0)


def test_protecting_the_road_also_restores_service():
    upgrades = (Upgrade("protect_r3", 25.0, ("R3",)),)
    best = optimise_upgrades(graph_with_empty_roads(), STORM, upgrades, budget=25.0)
    assert best.upgrades == ("protect_r3",)
    assert best.cost == pytest.approx(25.0)
    assert best.service_loss == pytest.approx(0.0)


def test_equal_loss_equal_cost_tie_goes_to_name_order():
    upgrades = (
        Upgrade("clear_d3", 35.0, ("D3",)),
        Upgrade("protect_r3", 35.0, ("R3",)),
    )
    best = optimise_upgrades(graph_with_empty_roads(), STORM, upgrades, budget=35.0)
    assert best.upgrades == ("clear_d3",)
    assert best.cost == pytest.approx(35.0)
    assert best.service_loss == pytest.approx(0.0)


def test_equal_loss_tie_prefers_the_lower_cost_plan():
    upgrades = (
        Upgrade("protect_r3", 30.0, ("R3",)),
        Upgrade("clear_d3", 35.0, ("D3",)),
    )
    best = optimise_upgrades(graph_with_empty_roads(), STORM, upgrades, budget=35.0)
    assert best.upgrades == ("protect_r3",)
    assert best.cost == pytest.approx(30.0)
    assert best.service_loss == pytest.approx(0.0)
