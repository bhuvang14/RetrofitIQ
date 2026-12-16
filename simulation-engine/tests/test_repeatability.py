"""Repeatability and purity tests.

The engine is deterministic by construction: no randomness, no probability
fields, and ``evaluate`` must not mutate its inputs.  These tests pin that down
so a future refactor cannot quietly introduce hidden state.
"""

from __future__ import annotations

import copy
import json

import pytest

from src import cascade_engine, hazard_model
from src.cascade_engine import evaluate
from src.hazard_model import Hazard, route_drainage

from tests.network_fixture import (
    RAIN_DEPTH_MM,
    base_graph,
    graph_with_empty_roads,
    graph_with_power_failure,
)

STORM = Hazard(rain_depth_mm=RAIN_DEPTH_MM)


def _fingerprint(result) -> str:
    """Stable JSON rendering of a cascade result."""
    return json.dumps(result.as_dict(), sort_keys=True, default=str)


# ---------------------------------------------------------------------------
# Repeated runs
# ---------------------------------------------------------------------------


def test_evaluate_is_repeatable_for_the_same_graph_object():
    graph = base_graph()
    first = evaluate(graph, STORM)
    second = evaluate(graph, STORM)
    assert _fingerprint(first) == _fingerprint(second)
    assert first.service_loss == second.service_loss


def test_evaluate_is_repeatable_across_freshly_built_graphs():
    first = evaluate(base_graph(), STORM)
    second = evaluate(base_graph(), STORM)
    assert _fingerprint(first) == _fingerprint(second)


@pytest.mark.parametrize(
    "factory",
    [base_graph, graph_with_empty_roads, graph_with_power_failure],
    ids=["base", "empty_roads", "power_failure"],
)
def test_repeatability_across_scenarios(factory):
    graph = factory()
    fingerprints = {_fingerprint(evaluate(graph, STORM)) for _ in range(5)}
    assert len(fingerprints) == 1


def test_routing_is_repeatable():
    network = hazard_model.network_from_graph(base_graph())
    runs = [route_drainage(network, STORM) for _ in range(5)]
    assert len({json.dumps(r.as_dict(), sort_keys=True) for r in runs}) == 1


def test_cascade_scores_are_repeatable():
    first = cascade_engine.cascade_scores(base_graph(), STORM)
    second = cascade_engine.cascade_scores(base_graph(), STORM)
    assert first == second


def test_step_order_does_not_leak_state_between_calls():
    """A run with upgrades must not affect the next un-upgraded run."""
    graph = base_graph()
    graph.nodes["D1"]["upgrade"] = "upgrade_d1"

    clean_first = evaluate(graph, STORM, upgrades=set())
    evaluate(graph, STORM, upgrades={"upgrade_d1"})
    clean_second = evaluate(graph, STORM, upgrades=set())
    assert _fingerprint(clean_first) == _fingerprint(clean_second)


# ---------------------------------------------------------------------------
# No side effects
# ---------------------------------------------------------------------------


def test_evaluate_does_not_mutate_the_input_graph():
    graph = base_graph()
    before_nodes = {n: copy.deepcopy(d) for n, d in graph.nodes(data=True)}
    before_edges = {(u, v): copy.deepcopy(d) for u, v, d in graph.edges(data=True)}

    evaluate(graph, STORM)
    evaluate(graph, STORM, upgrades={"any_upgrade"})

    assert graph.number_of_nodes() == len(before_nodes)
    assert graph.number_of_edges() == len(before_edges)
    for node, data in graph.nodes(data=True):
        assert data == before_nodes[node], f"node {node} was modified"
    for u, v, data in graph.edges(data=True):
        assert data == before_edges[(u, v)], f"edge {(u, v)} was modified"


def test_evaluate_does_not_mutate_the_hazard_or_the_upgrade_set():
    hazard = Hazard(rain_depth_mm=RAIN_DEPTH_MM, catchment_area_ha=1.0)
    snapshot = copy.deepcopy(hazard.__dict__)
    upgrades = {"upgrade_a", "upgrade_b"}
    upgrades_snapshot = set(upgrades)

    evaluate(base_graph(), hazard, upgrades=upgrades)

    assert hazard.__dict__ == snapshot
    assert upgrades == upgrades_snapshot


def test_evaluate_does_not_mutate_a_prebuilt_network():
    network = hazard_model.network_from_graph(base_graph())
    drain = network.drains["D1"]
    snapshot = (drain.capacity_m3s, drain.storage_m3, drain.area_ha, drain.downstream)

    evaluate(network, STORM)
    evaluate(network, STORM)

    assert (drain.capacity_m3s, drain.storage_m3, drain.area_ha, drain.downstream) == snapshot


def test_cascade_scores_does_not_mutate_the_graph():
    graph = base_graph()
    before = {n: copy.deepcopy(d) for n, d in graph.nodes(data=True)}
    cascade_engine.cascade_scores(graph, STORM)
    for node, data in graph.nodes(data=True):
        assert data == before[node]


# ---------------------------------------------------------------------------
# Determinism of the model itself
# ---------------------------------------------------------------------------


def test_no_probability_fields_are_produced():
    payload = json.dumps(evaluate(base_graph(), STORM).as_dict(), default=str).lower()
    for banned in ("probability", "probabilistic", "random", "likelihood", "chance", "monte"):
        assert banned not in payload


def test_asset_states_are_always_one_of_three():
    for factory in (base_graph, graph_with_empty_roads, graph_with_power_failure):
        result = evaluate(factory(), STORM)
        for state in (
            list(result.drain_states.values())
            + list(result.power_states.values())
            + list(result.facility_states.values())
        ):
            assert state in hazard_model.ASSET_STATES


def test_identical_inputs_give_identical_numbers_not_just_identical_labels():
    first = evaluate(base_graph(), STORM)
    second = evaluate(base_graph(), STORM)
    assert first.drain_utilisation == second.drain_utilisation
    assert first.drain_overflow_m3 == second.drain_overflow_m3
    assert first.blocked_roads == second.blocked_roads
    assert first.lost_priority_weight == second.lost_priority_weight
