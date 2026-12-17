"""The greedy search used for large catalogues, compared with the exact optimiser."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from geospatial import loader  # noqa: E402
from src import adaptation_sim as sim  # noqa: E402
from src import cascade_engine, config  # noqa: E402
from src.hazard_model import Hazard  # noqa: E402

REAL = loader.GEOSPATIAL_DIR / "koramangala_80ft_real.json"
CATALOGUE = loader.load_upgrades(loader.GEOSPATIAL_DIR / "upgrades_real.json", REAL)


def corridor_case(depth):
    graph = loader.attach_measures(loader.load_corridor(REAL), CATALOGUE)
    upgrades = [
        sim.Upgrade(u["id"], u["cost_base_inr"], (u["node"],), additive=u["type"] in loader.NATURE_TYPES)
        for u in CATALOGUE["upgrades"]]
    area = sum(data.get("area_ha", 0.0) for _n, data in graph.nodes(data=True))
    rain = Hazard(rain_depth_mm=depth, duration_hours=1, runoff_coefficient=0.7, catchment_area_ha=area)

    def evaluator(names):
        return cascade_engine.evaluate(graph, rain, names).service_loss

    return graph, rain, upgrades, evaluator


@pytest.mark.parametrize("depth", [10, 20, 30, 45, 60])
@pytest.mark.parametrize("budget", [0, 4_000_000, 20_000_000, 50_000_000, 200_000_000])
def test_greedy_stays_within_budget_and_never_beats_the_exact_optimum(depth, budget):
    graph, rain, upgrades, evaluator = corridor_case(depth)
    exact = sim.optimise_upgrades(graph, rain, upgrades, budget, evaluator)
    greedy = sim.greedy_benefit_per_cost(graph, rain, upgrades, budget, evaluator)
    assert greedy.cost <= budget
    assert greedy.service_loss >= exact.service_loss - 1e-9
    assert greedy.service_loss <= evaluator(set())


def made_up(losses):
    """Upgrades a, b, c of cost 1 each, scored by a table of chosen name sets."""
    upgrades = [sim.Upgrade(name, 1.0) for name in "abc"]

    def evaluator(names):
        return float(losses(frozenset(names)))

    return upgrades, evaluator


def test_greedy_matches_the_exact_optimum_when_benefits_simply_add():
    values = {"a": 5, "b": 3, "c": 1}
    upgrades, evaluator = made_up(lambda s: 10 - sum(values[n] for n in s))
    for budget in (0, 1, 2, 3):
        exact = sim.optimise_upgrades(None, None, upgrades, budget, evaluator)
        assert sim.greedy_benefit_per_cost(None, None, upgrades, budget, evaluator) == exact


def test_greedy_finds_two_upgrades_that_only_work_together():
    upgrades, evaluator = made_up(lambda s: 0 if {"a", "b"} <= s else 10)
    plan = sim.greedy_benefit_per_cost(None, None, upgrades, 2, evaluator)
    assert plan.upgrades == ("a", "b")


def test_greedy_can_be_worse_than_exact_and_says_so_through_its_method():
    # c looks best alone but blocks the better pair a + b under a budget of two
    table = {frozenset("c"): 4, frozenset("a"): 7, frozenset("b"): 7, frozenset("ab"): 0,
             frozenset("ac"): 3, frozenset("bc"): 3}
    upgrades, evaluator = made_up(lambda s: table.get(s, 10))
    exact = sim.optimise_upgrades(None, None, upgrades, 2, evaluator)
    greedy = sim.greedy_benefit_per_cost(None, None, upgrades, 2, evaluator)
    assert (exact.service_loss, greedy.service_loss) == (0, 3)


def test_the_method_switches_above_the_limit():
    upgrades, evaluator = made_up(lambda s: 10 - len(s))
    assert sim.best_plan(None, None, upgrades, 3, evaluator, max_exact=3)[1] == "exact"
    assert sim.best_plan(None, None, upgrades, 3, evaluator, max_exact=2)[1] == "greedy"
    assert len(CATALOGUE["upgrades"]) <= config.MAX_EXACT_UPGRADES


def test_a_large_catalogue_needs_far_fewer_evaluations_than_every_plan():
    calls = []
    upgrades = [sim.Upgrade(f"u{i:02d}", 1.0) for i in range(30)]

    def evaluator(names):
        calls.append(1)
        return float(100 - len(names))

    plan, method = sim.best_plan(None, None, upgrades, 5, evaluator)
    assert method == "greedy" and plan.cost == 5 and plan.service_loss == 95
    assert len(calls) < 500  # exhaustive search would need about a thousand million
