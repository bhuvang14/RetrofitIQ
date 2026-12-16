"""The end-to-end cascade tests: rain -> drain overflow -> blocked road -> lost service."""

from __future__ import annotations

import networkx as nx
import pytest

from src import cascade_engine, config, hazard_model
from src.cascade_engine import (
    EVALUATION_STEPS,
    T0_BASELINE,
    T1_DIRECT_STRESS,
    T2_CASCADE,
    T3_SERVICE_IMPACT,
    cascade_scores,
    evaluate,
    facility_priority,
)
from src.hazard_model import STATE_FAILED, STATE_NORMAL, STATE_STRESSED, Hazard

from tests.network_fixture import (
    TOTAL_PRIORITY_WEIGHT,
    base_graph,
    graph_with_empty_roads,
    graph_with_power_failure,
)

STORM = Hazard(rain_depth_mm=25.0)

# rain -> D1 loses 175 - 108 - 50 = 17 m3, which stays under the road-blocking
# overflow threshold, so R1 stays open in the base graph.
R1_OVERFLOW_M3 = 17.0


# ---------------------------------------------------------------------------
# Step contract
# ---------------------------------------------------------------------------


def test_steps_run_in_the_declared_order():
    assert EVALUATION_STEPS == (T0_BASELINE, T1_DIRECT_STRESS, T2_CASCADE, T3_SERVICE_IMPACT)


def test_result_contains_every_step():
    result = evaluate(base_graph(), STORM)
    assert set(result.steps) == set(EVALUATION_STEPS)
    assert result.steps[T0_BASELINE]["service_loss"] == 0.0
    assert result.steps[T1_DIRECT_STRESS]["drain_order"] == ["D1", "D2", "D3"]


def test_routing_is_upstream_to_downstream():
    result = evaluate(base_graph(), STORM)
    assert result.steps[T1_DIRECT_STRESS]["drain_order"] == ["D1", "D2", "D3"]
    assert result.drain_overflow_m3["D1"] == pytest.approx(R1_OVERFLOW_M3)
    assert result.drain_utilisation["D1"] == pytest.approx(1.6217, rel=1e-3)
    assert result.drain_states["D1"] == STATE_FAILED


def test_direct_stress_classifies_every_asset():
    result = evaluate(base_graph(), STORM)
    assert set(result.drain_states) == {"D1", "D2", "D3"}
    assert result.power_states["P1"] == STATE_NORMAL
    assert set(result.facility_states) == {"hospital", "clinic"}
    # the overflow threshold is what closes a road, and R1 stays under it
    assert result.blocked_roads == set()
    assert config.ROAD_OVERFLOW_THRESHOLD_M3 == 30.0


def test_healthy_network_baseline_loses_nothing():
    result = evaluate(base_graph(), STORM)
    assert result.total_priority_weight == pytest.approx(TOTAL_PRIORITY_WEIGHT)
    assert result.baseline_service_loss == 0.0
    assert result.service_loss == 0.0
    assert result.lost_facilities == set()


# ---------------------------------------------------------------------------
# The cascade that reaches a facility
# ---------------------------------------------------------------------------


def test_cascade_rain_overflow_blocks_a_road_and_cuts_off_a_clinic():
    """Full chain: throttled outlet D3 spills -> R3 impassable -> clinic unreachable -> 8 lost."""
    graph = graph_with_empty_roads()
    result = evaluate(graph, STORM)

    # 1. t1: the widened head drain conveys the storm, the throttled outlet cannot
    assert result.drain_overflow_m3.get("D1", 0.0) == 0.0
    assert result.drain_states["D3"] == STATE_FAILED
    assert result.drain_overflow_m3["D3"] == pytest.approx(175.0)  # the whole storm

    # 2. t2: the linked drain spills more than the config threshold
    network = hazard_model.network_from_graph(graph)
    routed = hazard_model.route_drainage(network, STORM)
    assert hazard_model.road_overflow_volume(network, routed, "R3") >= config.ROAD_OVERFLOW_THRESHOLD_M3
    assert result.blocked_roads == {"R3"}

    # 3. t3: the clinic hangs off R3, so it has no road path from the entry
    assert "clinic" in result.unreachable_facilities
    assert result.facility_states["clinic"] == STATE_FAILED

    # 4. the priority weight of the unreachable facility is the service loss
    assert result.service_loss == pytest.approx(8.0)
    assert result.lost_priority_weight == {"clinic": 8.0}

    # the hospital spur drains to D2, which never spills, so it survives
    assert "R4" in result.reachable_nodes
    assert result.facility_states["hospital"] == STATE_NORMAL


def test_cascade_reachability_is_computed_from_the_entry_node():
    result = evaluate(graph_with_empty_roads(), STORM)
    assert {"R1", "R2", "R4", "hospital"} <= result.reachable_nodes
    assert "R3" not in result.reachable_nodes
    assert "clinic" not in result.reachable_nodes
    assert result.steps[T2_CASCADE]["entry_node"] == "R1"


def test_blocking_the_hospital_spur_reaches_the_hospital_too():
    graph = graph_with_empty_roads()
    graph.nodes["R4"]["drain"] = "D3"  # both spurs now sit on the throttled outlet
    graph.remove_edge("R4", "D2")
    graph.add_edge("R4", "D3", link="drain")

    result = evaluate(graph, Hazard(rain_depth_mm=10.0))

    assert result.drain_overflow_m3.get("D1", 0.0) == 0.0
    assert result.blocked_roads == {"R3", "R4"}
    assert result.unreachable_facilities == {"hospital", "clinic"}
    assert result.service_loss == pytest.approx(TOTAL_PRIORITY_WEIGHT)


def test_removing_the_blockage_restores_service():
    """Same storm, one upgrade: the flooded outlet is cleared and nothing is lost."""
    graph = graph_with_empty_roads()
    graph.nodes["D3"]["upgrade"] = "clear_d3"

    without = evaluate(graph, STORM)
    with_upgrade = evaluate(graph, STORM, upgrades={"clear_d3"})

    assert without.service_loss == pytest.approx(8.0)
    assert with_upgrade.drain_states["D3"] == STATE_NORMAL
    assert with_upgrade.drain_overflow_m3.get("D3", 0.0) == 0.0
    assert with_upgrade.service_loss == 0.0
    assert with_upgrade.upgrade_effects["protected_drains"] == 1


def test_power_failure_reaches_both_facilities_through_the_pump():
    result = evaluate(graph_with_power_failure(), STORM)

    assert result.power_states["P1"] == STATE_FAILED
    assert result.failed_power_nodes == {"P1"}
    # the pump at D1 stops, so it can no longer pass flow
    assert result.stopped_pumps == {"D1"}
    assert result.drain_states["D1"] == STATE_FAILED
    # both facilities depend on P1
    assert result.unpowered_facilities == {"hospital", "clinic"}
    assert result.service_loss == pytest.approx(TOTAL_PRIORITY_WEIGHT)


def test_facility_depends_on_its_power_node_only():
    graph = base_graph()
    graph.add_node("P2", layer="power", capacity_mw=6.0, load_mw=3.0)
    graph.add_edge("hospital", "P2", link="power")
    graph.nodes["P2"]["capacity_mw"] = 0.0  # only the hospital's substation dies

    result = evaluate(graph, STORM)
    assert result.failed_power_nodes == {"P2"}
    assert result.unpowered_facilities == {"hospital"}
    assert result.service_loss == pytest.approx(10.0)


# ---------------------------------------------------------------------------
# Service-loss accounting
# ---------------------------------------------------------------------------


def test_service_loss_is_the_sum_of_priority_weights():
    result = evaluate(graph_with_power_failure(), STORM)
    assert result.service_loss == pytest.approx(sum(result.lost_priority_weight.values()))
    assert result.service_loss == pytest.approx(10.0 + 8.0)


def test_lost_facilities_are_reported_with_reasons():
    result = evaluate(graph_with_empty_roads(), STORM)
    entries = {entry["facility"]: entry for entry in result.steps[T3_SERVICE_IMPACT]["lost_facilities"]}
    assert entries["clinic"]["reasons"] == ["unreachable"]
    assert entries["clinic"]["priority_weight"] == 8.0


def test_baseline_outage_is_counted_without_any_storm():
    graph = base_graph()
    graph.nodes["clinic"]["baseline_lost"] = True
    result = evaluate(graph, Hazard(rain_depth_mm=0.0, catchment_area_ha=0.0))

    assert result.baseline_service_loss == pytest.approx(8.0)
    assert result.service_loss == pytest.approx(8.0)
    assert "clinic" in result.lost_facilities


def test_over_capacity_facility_is_lost_even_when_reachable():
    graph = base_graph()
    graph.nodes["hospital"]["capacity"] = 20.0
    graph.nodes["hospital"]["load"] = 25.0

    result = evaluate(graph, STORM)
    assert result.over_capacity_facilities == {"hospital"}
    assert "hospital" in result.reachable_nodes
    assert "hospital" in result.lost_facilities
    assert result.service_loss == pytest.approx(10.0)


def test_priority_weight_falls_back_to_service_type_then_to_one():
    graph = nx.Graph()
    graph.add_node("h", layer="critical_service", service_type="hospital")
    graph.add_node("x", layer="critical_service", priority_weight=3.5)
    graph.add_node("y", layer="critical_service", service_type="unknown_kind")
    assert facility_priority(graph, "h") == 10.0
    assert facility_priority(graph, "x") == 3.5
    assert facility_priority(graph, "y") == 1.0


# ---------------------------------------------------------------------------
# Cascade scores
# ---------------------------------------------------------------------------


def test_cascade_score_is_service_loss_when_that_asset_alone_fails():
    scores = cascade_scores(base_graph(), STORM)

    assert set(scores) == {"D1", "D2", "D3", "P1", "R1", "R2", "R3", "R4"}
    # the substation is the single point of failure for both facilities
    assert scores["P1"] == pytest.approx(TOTAL_PRIORITY_WEIGHT)
    # D2 blocks R2 on the entry path; D3 blocks both spurs R3 and R4
    assert scores["D2"] == pytest.approx(TOTAL_PRIORITY_WEIGHT)
    assert scores["D3"] == pytest.approx(TOTAL_PRIORITY_WEIGHT)
    assert scores["R3"] == pytest.approx(8.0)
    assert scores["R4"] == pytest.approx(10.0)


def test_cascade_score_of_a_flooding_asset_is_reported_in_service_loss_units():
    scores = cascade_scores(base_graph(), STORM)
    # a score does not depend on the storm depth
    assert scores == cascade_scores(base_graph(), Hazard(rain_depth_mm=500.0))
    # failing the head drain D1 alone blocks R1, the entry road itself
    assert scores["D1"] == pytest.approx(TOTAL_PRIORITY_WEIGHT)
    assert all(0.0 <= score <= TOTAL_PRIORITY_WEIGHT for score in scores.values())


def test_cascade_scores_respect_upgrades():
    graph = base_graph()
    graph.nodes["P1"]["upgrade"] = "harden_p1"
    protected = cascade_scores(graph, STORM, upgrades={"harden_p1"})
    assert protected["P1"] == 0.0


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------


def test_evaluate_rejects_a_bad_hazard():
    with pytest.raises(TypeError):
        evaluate(base_graph(), {"rain_depth_mm": 25.0})


def test_evaluate_rejects_a_bad_network():
    with pytest.raises(TypeError):
        evaluate("not-a-graph", STORM)


def test_no_entry_flag_falls_back_to_the_leftmost_road_node():
    graph = base_graph()
    graph.remove_edge("R1", "R2")
    graph.add_edge("R1", "R2", kind="road")  # drop the entry flag

    result = evaluate(graph, STORM)
    # with no explicit entry flag the walk starts at the leftmost road node,
    # so R1 is still the entry and the whole road network stays reachable
    assert result.steps[T2_CASCADE]["entry_node"] == "R1"
    assert result.reachable_nodes == {"R1", "R2", "R3", "R4", "hospital", "clinic"}
    assert result.unreachable_facilities == set()
    assert result.service_loss == 0.0


def test_clinic_spur_blocks_alone_and_a_d3_upgrade_restores_service():
    """The outlet floods the clinic spur only; clearing D3 brings the clinic back."""
    graph = graph_with_empty_roads()
    result = evaluate(graph, STORM)

    assert result.blocked_roads == {"R3"}
    assert "clinic" in result.lost_facilities
    assert "hospital" not in result.lost_facilities
    assert result.service_loss == pytest.approx(8.0)

    graph.nodes["D3"]["upgrade"] = "clear_d3"
    upgraded = evaluate(graph, STORM, upgrades={"clear_d3"})

    assert upgraded.service_loss == pytest.approx(0.0)
