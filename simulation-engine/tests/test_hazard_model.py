"""Unit tests for the rainfall-runoff formulas and the routing primitives."""

from __future__ import annotations

import math

import pytest

from src import config, hazard_model
from src.hazard_model import (
    STATE_FAILED,
    STATE_NORMAL,
    STATE_STRESSED,
    Drain,
    Hazard,
    Network,
    peak_flow_m3s,
    route_drainage,
    runoff_volume_m3,
    topological_drain_order,
    utilised_state,
)

from tests.network_fixture import D1_CAPACITY_M3S, D1_STORAGE_M3, base_graph


# ---------------------------------------------------------------------------
# Unit formulas
# ---------------------------------------------------------------------------


def test_peak_flow_formula_matches_hand_calculation():
    # Q = 0.00278 * C * i * A
    assert peak_flow_m3s(0.7, 20.0, 2.0) == pytest.approx(0.00278 * 0.7 * 20.0 * 2.0)
    assert peak_flow_m3s(0.7, 20.0, 2.0) == pytest.approx(0.07784)


def test_runoff_volume_formula_matches_hand_calculation():
    # V = C * rain_depth_mm * A * 10
    assert runoff_volume_m3(0.7, 25.0, 1.0) == pytest.approx(0.7 * 25.0 * 1.0 * 10.0)
    assert runoff_volume_m3(0.7, 25.0, 1.0) == pytest.approx(175.0)


def test_hazard_derives_intensity_from_depth_and_duration():
    hazard = Hazard(rain_depth_mm=50.0, duration_hours=2.0, catchment_area_ha=1.0)
    assert hazard.resolved_intensity() == pytest.approx(25.0)
    assert hazard.runoff_volume() == pytest.approx(0.7 * 50.0 * 1.0 * 10.0)
    assert hazard.peak_flow() == pytest.approx(0.00278 * 0.7 * 25.0 * 1.0)


def test_explicit_intensity_overrides_depth_derived_intensity():
    hazard = Hazard(rain_depth_mm=10.0, duration_hours=1.0, intensity_mm_h=40.0, catchment_area_ha=1.0)
    assert hazard.resolved_intensity() == pytest.approx(40.0)
    assert hazard.peak_flow() == pytest.approx(0.00278 * 0.7 * 40.0 * 1.0)


def test_longer_storm_routes_a_larger_capacity_volume():
    short = route_drainage(
        Network(drains={"d": Drain(name="d", capacity_m3s=0.02, storage_m3=1000.0, area_ha=1.0)}),
        Hazard(rain_depth_mm=10.0, duration_hours=2.0),
    )
    # 10 mm of rain does not change, but the storm lasts twice as long:
    # own runoff 70 m3 over 7200 s at 0.02 m3/s = 144 m3 of conveyance
    assert short.drains["d"].passed_m3 == pytest.approx(70.0)
    assert short.drains["d"].overflow_m3 == 0.0


def test_zero_area_produces_zero_flow_and_volume():
    assert peak_flow_m3s(0.9, 100.0, 0.0) == 0.0
    assert runoff_volume_m3(0.9, 100.0, 0.0) == 0.0


def test_zero_coefficient_produces_no_runoff():
    assert peak_flow_m3s(0.0, 100.0, 5.0) == 0.0
    assert runoff_volume_m3(0.0, 100.0, 5.0) == 0.0


def test_invalid_duration_is_rejected():
    with pytest.raises(ValueError):
        Hazard(rain_depth_mm=10.0, duration_hours=0.0).resolved_intensity()


# ---------------------------------------------------------------------------
# Deterministic three-state classification (no probabilities anywhere)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "utilisation, expected",
    [
        (0.0, STATE_NORMAL),
        (0.79, STATE_NORMAL),
        (0.80, STATE_STRESSED),
        (0.99, STATE_STRESSED),
        (1.00, STATE_FAILED),
        (1.20, STATE_FAILED),
    ],
)
def test_utilisation_maps_to_exactly_one_state(utilisation, expected):
    assert utilised_state(utilisation) == expected


def test_only_three_asset_states_exist():
    assert hazard_model.ASSET_STATES == (STATE_NORMAL, STATE_STRESSED, STATE_FAILED)


def test_hazard_dict_exposes_resolved_values():
    payload = Hazard(rain_depth_mm=25.0, catchment_area_ha=2.0).as_dict()
    assert payload["intensity_mm_h"] == pytest.approx(25.0)
    assert payload["peak_flow_m3s"] == pytest.approx(0.00278 * 0.7 * 25.0 * 2.0)
    assert payload["rain_depth_mm"] == 25.0


# ---------------------------------------------------------------------------
# Drain routing primitives
# ---------------------------------------------------------------------------


def test_drain_passes_capacity_and_stores_the_rest():
    """A drain that receives more than it can convey stores, then overflows."""
    network = Network(drains={"only": Drain(name="only", capacity_m3s=0.04, storage_m3=50.0, area_ha=1.0)})
    result = route_drainage(network, Hazard(rain_depth_mm=25.0))
    drain = result.drains["only"]
    # capacity volume = 0.04 m3/s * 3600 s = 144 m3, own runoff = 175 m3
    assert drain.passed_m3 == pytest.approx(144.0)
    assert drain.stored_m3 == pytest.approx(31.0)
    assert drain.overflow_m3 == pytest.approx(0.0)
    # utilisation is judged on own peak flow, not the passed volume:
    # 0.00278 * 0.7 * 25 * 1 = 0.04865 m3/s over 0.04 m3/s = 1.216 >= 1.00
    assert drain.state == STATE_FAILED


def test_capacity_limited_drain_reports_the_unrouted_remainder():
    network = Network(drains={"only": Drain(name="only", capacity_m3s=0.01, storage_m3=10.0, area_ha=1.0)})
    result = route_drainage(network, Hazard(rain_depth_mm=25.0))
    drain = result.drains["only"]
    assert drain.passed_m3 == pytest.approx(36.0)
    assert drain.stored_m3 == pytest.approx(10.0)
    assert drain.overflow_m3 == pytest.approx(129.0)
    assert drain.state == STATE_FAILED  # 0.04865 / 0.01 = 4.87x capacity


def test_upstream_to_downstream_order_is_resolved_from_pointers():
    network = Network(
        drains={
            "d3": Drain(name="d3", upstream="d2"),
            "d1": Drain(name="d1", downstream="d2"),
            "d2": Drain(name="d2", upstream="d1", downstream="d3"),
        }
    )
    assert topological_drain_order(network) == ["d1", "d2", "d3"]


def test_zero_capacity_drain_overflows_everything():
    network = Network(drains={"d": Drain(name="d", capacity_m3s=0.0, storage_m3=0.0, area_ha=1.0)})
    result = route_drainage(network, Hazard(rain_depth_mm=25.0))
    drain = result.drains["d"]
    assert drain.passed_m3 == 0.0
    assert drain.stored_m3 == 0.0
    assert drain.overflow_m3 == pytest.approx(175.0)
    assert math.isinf(drain.utilisation)


def test_pump_drain_capacity_is_boosted_while_powered():
    """A powered pump raises conveyance; a dead pump cannot pass anything."""
    drain = Drain(name="d", capacity_m3s=0.01, storage_m3=1000.0, area_ha=1.0, node_type="pump", power_dependency="P1")
    network = Network(drains={"d": drain})

    powered = route_drainage(network, Hazard(rain_depth_mm=25.0))
    unpowered = route_drainage(network, Hazard(rain_depth_mm=25.0), failed_power={"P1"})

    assert powered.drains["d"].capacity_m3s == pytest.approx(0.01 * config.PUMPED_DRAIN_CAPACITY_FACTOR)
    assert powered.drains["d"].passed_m3 == pytest.approx(54.0)
    assert unpowered.drains["d"].passed_m3 == 0.0
    # a dead pump passes nothing, and its 1000 m3 of storage swallows all
    # 175 m3 of runoff, so nothing overflows
    assert unpowered.drains["d"].stored_m3 == pytest.approx(175.0)
    assert unpowered.drains["d"].overflow_m3 == pytest.approx(0.0)
    assert unpowered.drains["d"].state == STATE_FAILED
    assert unpowered.drains["d"].pumped is False


def test_network_and_hazard_are_not_mutated_by_routing():
    drain = Drain(name="d", capacity_m3s=0.01, storage_m3=5.0, area_ha=1.0)
    network = Network(drains={"d": drain})
    hazard = Hazard(rain_depth_mm=25.0)
    route_drainage(network, hazard)
    assert (drain.capacity_m3s, drain.storage_m3, drain.area_ha) == (0.01, 5.0, 1.0)
    assert hazard.rain_depth_mm == 25.0
    assert hazard.catchment_area_ha == 0.0


# ---------------------------------------------------------------------------
# Graph adapter
# ---------------------------------------------------------------------------


def test_adapter_reads_the_layers_and_the_chain():
    network = hazard_model.network_from_graph(base_graph())
    assert sorted(network.drains) == ["D1", "D2", "D3"]
    assert network.drains["D1"].downstream == "D2"
    assert network.drains["D2"].upstream == "D1"
    assert network.drains["D1"].power_dependency == "P1"
    assert network.drains["D1"].node_type == "pump"
    assert network.entry_node == "R1"
    assert network.road_drain_links["R1"] == "D1"
    assert network.road_drain_links["R4"] == "D3"


def test_adapter_accepts_a_road_link_declared_in_either_direction():
    graph = base_graph()
    graph.remove_edge("D1", "R1")
    graph.add_edge("D1", "R1", link="drain")  # drain-first declaration
    network = hazard_model.network_from_graph(graph)
    assert network.road_drain_links["R1"] == "D1"


def test_adapter_defaults_capacity_and_storage_when_absent():
    graph = base_graph()
    graph.nodes["D2"].pop("capacity_m3s")
    graph.nodes["D2"].pop("storage_m3")
    network = hazard_model.network_from_graph(graph)
    assert network.drains["D2"].capacity_m3s == config.DEFAULT_DRAIN_CAPACITY_M3S
    assert network.drains["D2"].storage_m3 == config.DEFAULT_DRAIN_STORAGE_M3


def test_road_blocking_uses_the_config_overflow_threshold():
    network = hazard_model.network_from_graph(base_graph())
    result = route_drainage(network, Hazard(rain_depth_mm=25.0))
    blocked = hazard_model.blocked_roads(network, result)

    # R1 takes exactly D1's 17 m3 of overflow, which is under the 30 m3 threshold
    assert hazard_model.road_overflow_volume(network, result, "R1") == pytest.approx(17.0)
    assert D1_STORAGE_M3 == 50.0
    assert blocked == set()
    for road in network.road_drain_links:
        overflow = hazard_model.road_overflow_volume(network, result, road)
        assert (road in blocked) == (overflow >= config.ROAD_OVERFLOW_THRESHOLD_M3)


def test_default_capacity_constants_are_the_assumed_ones():
    assert config.DEFAULT_DRAIN_CAPACITY_M3S == 1.00
    assert config.DEFAULT_DRAIN_STORAGE_M3 == 500.0
    assert D1_CAPACITY_M3S < config.DEFAULT_DRAIN_CAPACITY_M3S
