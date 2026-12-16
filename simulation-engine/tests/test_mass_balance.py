"""Mass-balance tests: every drain must conserve water exactly.

For each drain ``inflow == passed + stored + overflow``; the same identity must
hold for the whole catchment, and the only water that leaves the system is what
the outlet passes.
"""

from __future__ import annotations

import pytest

from src import hazard_model
from src.hazard_model import Drain, Hazard, Network, route_drainage, runoff_volume_m3

from tests.network_fixture import RAIN_DEPTH_MM, base_graph, graph_with_empty_roads

EPS = 1e-9

# assumed: storms used to probe the balance across normal / stressed / failed regimes
STORMS = [
    Hazard(rain_depth_mm=1.0),  # trivially small, nothing overflows
    Hazard(rain_depth_mm=10.0),  # below D1 capacity volume
    Hazard(rain_depth_mm=25.0),  # the fixture's design storm
    Hazard(rain_depth_mm=100.0),  # severe, everything overflows
]


@pytest.mark.parametrize("hazard", STORMS, ids=lambda h: f"{h.rain_depth_mm}mm")
def test_mass_balance_holds_for_every_drain(hazard):
    network = hazard_model.network_from_graph(base_graph())
    result = route_drainage(network, hazard)

    for name, drain in result.drains.items():
        residual = drain.inflow_m3 - (drain.passed_m3 + drain.stored_m3 + drain.overflow_m3)
        assert abs(residual) <= EPS, f"{name} leaks {residual} m3"


@pytest.mark.parametrize("hazard", STORMS, ids=lambda h: f"{h.rain_depth_mm}mm")
def test_mass_balance_holds_for_the_whole_catchment(hazard):
    network = hazard_model.network_from_graph(base_graph())
    result = route_drainage(network, hazard)

    assert abs(result.mass_balance_residual_m3) <= EPS
    # system level: the external runoff entering the catchment leaves it as
    # out-of-system discharge, storage or overflow.  Passed volume is internal
    # transfer, so it is not counted again here.
    assert result.total_inflow_m3 == pytest.approx(result.total_runoff_volume_m3, abs=EPS)
    assert result.total_runoff_volume_m3 == pytest.approx(
        result.draining_out_of_system_m3 + result.total_stored_m3 + result.total_overflow_m3,
        abs=EPS,
    )


def test_catchment_inflow_equals_total_runoff_on_a_single_chained_system():
    """D1 is the only drain with a catchment, so total inflow == its own runoff."""
    hazard = Hazard(rain_depth_mm=RAIN_DEPTH_MM)
    network = hazard_model.network_from_graph(base_graph())
    result = route_drainage(network, hazard)

    expected_runoff = runoff_volume_m3(hazard.runoff_coefficient, hazard.rain_depth_mm, 1.0)
    assert expected_runoff == pytest.approx(175.0)
    assert result.total_inflow_m3 == pytest.approx(expected_runoff)
    assert result.total_runoff_volume_m3 == pytest.approx(expected_runoff)


def test_passed_flow_enters_the_next_drain():
    """Downstream inflow is exactly the upstream passed volume."""
    network = hazard_model.network_from_graph(base_graph())
    result = route_drainage(network, Hazard(rain_depth_mm=RAIN_DEPTH_MM))

    d1, d2, d3 = result.drains["D1"], result.drains["D2"], result.drains["D3"]
    assert d2.inflow_m3 == pytest.approx(d1.passed_m3)
    assert d3.inflow_m3 == pytest.approx(d2.passed_m3)
    # D2/D3 have no catchment of their own
    assert d2.inflow_m3 == pytest.approx(108.0)
    assert d3.overflow_m3 == 0.0


def test_outlet_passes_the_surplus_out_of_the_system():
    network = hazard_model.network_from_graph(base_graph())
    result = route_drainage(network, Hazard(rain_depth_mm=RAIN_DEPTH_MM))
    assert result.draining_out_of_system_m3 == pytest.approx(result.drains["D3"].passed_m3)
    assert result.draining_out_of_system_m3 == pytest.approx(108.0)


def test_nothing_is_created_or_destroyed_when_the_outlet_is_closed():
    """Closing the outlet can only shift water into storage or overflow."""
    network = hazard_model.network_from_graph(base_graph())
    network.drains["D3"].capacity_m3s = 0.0
    result = route_drainage(network, Hazard(rain_depth_mm=RAIN_DEPTH_MM))

    assert result.drains["D3"].passed_m3 == 0.0
    assert result.drains["D3"].overflow_m3 == pytest.approx(108.0)
    assert result.draining_out_of_system_m3 == 0.0
    # nothing leaves the system, so the external runoff is all stored or spilt
    assert result.total_runoff_volume_m3 == pytest.approx(
        result.total_stored_m3 + result.total_overflow_m3
    )
    assert abs(result.mass_balance_residual_m3) <= EPS


def test_mass_balance_with_a_collapsed_drain():
    """A failed drain routes everything to overflow instead of leaking it."""
    network = hazard_model.network_from_graph(base_graph())
    result = route_drainage(network, Hazard(rain_depth_mm=RAIN_DEPTH_MM), failed_drains={"D2"})

    d2 = result.drains["D2"]
    assert d2.passed_m3 == 0.0
    assert d2.stored_m3 == 0.0
    assert d2.overflow_m3 == pytest.approx(d2.inflow_m3)
    assert d2.state == "failed"
    assert abs(result.mass_balance_residual_m3) <= EPS


def test_mass_balance_on_a_standalone_drain():
    network = Network(drains={"d": Drain(name="d", capacity_m3s=0.005, storage_m3=20.0, area_ha=2.0)})
    result = route_drainage(network, Hazard(rain_depth_mm=40.0))
    drain = result.drains["d"]

    # own runoff = 0.7 * 40 * 2 * 10 = 560 m3; capacity volume = 18 m3
    assert drain.inflow_m3 == pytest.approx(560.0)
    assert drain.passed_m3 == pytest.approx(18.0)
    assert drain.stored_m3 == pytest.approx(20.0)
    assert drain.overflow_m3 == pytest.approx(522.0)
    assert abs(drain.mass_balance_residual) <= EPS


def test_storage_limit_is_never_exceeded():
    for hazard in STORMS:
        network = hazard_model.network_from_graph(graph_with_empty_roads())
        result = route_drainage(network, hazard)
        for name, drain in result.drains.items():
            limit = network.drains[name].storage_m3
            assert drain.stored_m3 <= limit + EPS
            assert drain.overflow_m3 >= -EPS
