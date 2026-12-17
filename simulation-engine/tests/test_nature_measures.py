"""Nature-based measures: less runoff or more storage on one drain's catchment."""

import copy
import sys
from pathlib import Path

import networkx as nx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from geospatial import loader  # noqa: E402
from src import cascade_engine  # noqa: E402
from src.hazard_model import Hazard, network_from_graph, route_drainage  # noqa: E402

REAL = loader.GEOSPATIAL_DIR / "koramangala_80ft_real.json"
CATALOGUE = loader.load_upgrades(loader.GEOSPATIAL_DIR / "upgrades_real.json", REAL)
MEASURES = {u["type"]: u for u in CATALOGUE["upgrades"] if u["type"] in loader.NATURE_TYPES}


def corridor(level="base"):
    return loader.attach_measures(loader.load_corridor(REAL), CATALOGUE, level)


def storm(graph, depth=30.0):
    area = sum(data.get("area_ha", 0.0) for _n, data in graph.nodes(data=True))
    return Hazard(rain_depth_mm=depth, duration_hours=1, runoff_coefficient=0.7,
                  catchment_area_ha=area)


def route(graph, active=()):
    return route_drainage(network_from_graph(graph), storm(graph), active_measures=active)


def test_all_three_types_are_in_the_catalogue():
    assert set(MEASURES) == {"bioswale", "retention", "permeable_paving"}


@pytest.mark.parametrize("kind", sorted(loader.NATURE_TYPES))
def test_each_measure_cuts_overflow_and_the_water_still_balances(kind):
    graph, item = corridor(), MEASURES[kind]
    plain, changed = route(graph), route(graph, [item["id"]])

    assert changed.total_overflow_m3 < plain.total_overflow_m3
    assert changed.drains[item["node"]].overflow_m3 < plain.drains[item["node"]].overflow_m3
    for drain in changed.drains.values():
        assert drain.mass_balance_residual == pytest.approx(0, abs=1e-9)
    assert changed.mass_balance_residual_m3 == pytest.approx(0, abs=1e-6)
    # rain that falls either reaches the drains or is intercepted
    assert changed.total_runoff_volume_m3 + changed.total_intercepted_m3 == pytest.approx(
        plain.total_runoff_volume_m3)
    assert changed.total_runoff_volume_m3 == pytest.approx(
        changed.total_stored_m3 + changed.total_overflow_m3 + changed.draining_out_of_system_m3)


@pytest.mark.parametrize("kind", sorted(loader.NATURE_TYPES))
def test_each_measure_reaches_the_cascade(kind):
    graph, item = corridor("high"), MEASURES[kind]
    plain = cascade_engine.evaluate(graph, storm(graph))
    changed = cascade_engine.evaluate(graph, storm(graph), {item["id"]})

    assert sum(changed.drain_overflow_m3.values()) < sum(plain.drain_overflow_m3.values())
    assert changed.blocked_roads <= plain.blocked_roads
    assert changed.service_loss <= plain.service_loss
    assert changed.steps["t1_direct_stress"]["runoff_volume_m3"] <= \
        plain.steps["t1_direct_stress"]["runoff_volume_m3"]


def test_a_measure_that_is_switched_off_changes_nothing():
    graph = corridor()
    bare = loader.load_corridor(REAL)
    assert cascade_engine.evaluate(graph, storm(graph)).as_dict() == \
        cascade_engine.evaluate(bare, storm(bare)).as_dict()


def test_a_run_leaves_the_graph_alone():
    graph = corridor()
    before = copy.deepcopy(nx.node_link_data(graph, edges="edges"))
    cascade_engine.evaluate(graph, storm(graph), {u["id"] for u in MEASURES.values()})
    assert nx.node_link_data(graph, edges="edges") == before


def test_stronger_assumptions_never_give_more_overflow():
    every = [u["id"] for u in MEASURES.values()]
    totals = [route(corridor(level), every).total_overflow_m3 for level in ("low", "base", "high")]
    assert totals[0] >= totals[1] >= totals[2]


def test_an_impossible_effect_is_rejected():
    graph = loader.load_corridor(REAL)
    graph.nodes["dr_sw1"]["measures"] = {"x": {"runoff_reduction": 1.5}}
    with pytest.raises(ValueError):
        network_from_graph(graph)


@pytest.mark.parametrize("mutate", [
    lambda item: item.pop("runoff_reduction"),
    lambda item: item["runoff_reduction"].update(high=1.5),
    lambda item: item["added_storage_m3"].update(low=-1),
    lambda item: item.pop("effect_provenance"),
    lambda item: item.update(node="pw_substation"),
])
def test_the_loader_rejects_a_bad_effect(mutate):
    catalogue = copy.deepcopy(CATALOGUE)
    mutate(next(u for u in catalogue["upgrades"] if u["type"] == "bioswale"))
    with pytest.raises(loader.ProvenanceError):
        loader.validate_upgrades(catalogue, loader._read_payload(REAL))
