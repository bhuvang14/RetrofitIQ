"""Drain networks that branch: every tributary must reach the drain it feeds."""

import pytest

from src.hazard_model import Drain, Hazard, Network, route_drainage, topological_drain_order


def _network(*drains):
    return Network(drains={d.name: d for d in drains})


def _drain(name, **values):
    return Drain(name=name, capacity_m3s=100.0, storage_m3=0.0, **values)


def test_both_branches_reach_the_junction():
    # the junction names only one of its two tributaries as "upstream"
    network = _network(
        _drain("b_join", upstream="a_left"),
        _drain("a_left", area_ha=10.0, downstream="b_join"),
        _drain("z_right", area_ha=10.0, downstream="b_join"),
    )
    result = route_drainage(network, Hazard(rain_depth_mm=30.0))

    assert result.drain_order.index("z_right") < result.drain_order.index("b_join")
    assert result.drains["b_join"].inflow_m3 == pytest.approx(result.total_runoff_volume_m3)
    assert result.draining_out_of_system_m3 == pytest.approx(result.total_runoff_volume_m3)


def test_loop_in_the_downstream_links_is_refused():
    network = _network(_drain("a", downstream="b"), _drain("b", downstream="a"),
                       _drain("c", downstream="a"))
    with pytest.raises(ValueError, match="loop"):
        topological_drain_order(network)
