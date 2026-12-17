"""The synthetic corridor dataset and its loader."""

from __future__ import annotations

import copy
import json

import networkx as nx
import pytest

from geospatial import loader
from src import cascade_engine, hazard_model

RAW = json.loads(loader.DATA_FILE.read_text(encoding="utf-8"))
UPGRADES = json.loads((loader.GEOSPATIAL_DIR / "upgrades.json").read_text(encoding="utf-8"))


def write(tmp_path, payload, name="corridor.json"):
    path = tmp_path / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def storm(graph, depth=60.0):
    area = sum(data.get("area_ha", 0.0) for _n, data in graph.nodes(data=True))
    return hazard_model.Hazard(rain_depth_mm=depth, catchment_area_ha=area)


def test_exact_size_and_layers():
    graph = loader.load_corridor()
    assert graph.number_of_nodes() == 25
    assert graph.number_of_edges() == 32
    layers = {}
    for _node, data in graph.nodes(data=True):
        layers[data["layer"]] = layers.get(data["layer"], 0) + 1
    assert layers == {"drainage": 7, "road": 11, "power": 2, "critical_service": 5}


def test_required_attributes():
    graph = loader.load_corridor()
    required = {
        "drainage": {"capacity_m3s", "storage_m3", "area_ha", "upstream", "downstream"},
        "road": {"drain"},
        "power": {"capacity_mw", "load_mw"},
        "critical_service": {"service_type", "priority_weight", "road", "power"},
    }
    for node, data in graph.nodes(data=True):
        assert required[data["layer"]] <= set(data), node
    for a, b, data in graph.edges(data=True):
        assert data.get("kind") in {"road", "access"} or data.get("link") in {"drain", "power"}, (a, b)


def test_every_value_has_a_provenance_class():
    graph = loader.load_corridor()
    for node, data in graph.nodes(data=True):
        labels = graph.graph["provenance"][node]
        assert set(data) <= set(labels), node
        assert set(labels.values()) <= set(loader.PROVENANCE_CLASSES)


def test_nothing_is_claimed_as_real_geometry():
    assert "REAL_SOURCE_GEOMETRY" not in json.dumps([RAW["nodes"], RAW["edges"]])


def test_is_a_connected_networkx_graph_with_a_drain_chain():
    graph = loader.load_corridor()
    assert isinstance(graph, nx.Graph) and nx.is_connected(graph)
    network = loader.load_network()
    order = hazard_model.topological_drain_order(network)
    assert order[0] == "dr_koramangala_head" and order[-1] == "dr_outlet" and len(order) == 7


@pytest.mark.parametrize("mutate", [
    lambda p: p["nodes"][0]["provenance"].pop("capacity_m3s"),
    lambda p: p["nodes"][0]["provenance"].update(capacity_m3s="MEASURED"),
    lambda p: p["edges"][0]["provenance"].pop("kind"),
    lambda p: p["nodes"][0]["provenance"].update(ghost="SYNTHETIC_ASSET"),
    lambda p: p["edges"][0].update(target="nowhere"),
    lambda p: p["corridor"].update(entry_road="dr_outlet"),
    lambda p: p.update(schema="other"),
])
def test_bad_or_missing_provenance_is_rejected(tmp_path, mutate):
    payload = copy.deepcopy(RAW)
    mutate(payload)
    with pytest.raises(loader.ProvenanceError):
        loader.load_corridor(write(tmp_path, payload))


def test_upgrade_catalogue_loads_and_matches_the_corridor():
    catalogue = loader.load_upgrades()
    assert len(catalogue["upgrades"]) == 10
    assert len({u["id"] for u in catalogue["upgrades"]}) == 10
    assert all(u["cost_provenance"] == "USER_ASSUMPTION" for u in catalogue["upgrades"])


@pytest.mark.parametrize("mutate", [
    lambda c: c["upgrades"][0].update(node="nowhere"),
    lambda c: c["upgrades"][0].update(node="dr_outlet"),
    lambda c: c["upgrades"][0].update(cost_base_inr=-1),
    lambda c: c["upgrades"][0].pop("cost_low_inr"),
    lambda c: c["upgrades"][0].pop("cost_high_inr"),
    lambda c: c["upgrades"][0].update(cost_low_inr=c["upgrades"][0]["cost_base_inr"] + 1),
    lambda c: c["upgrades"][0].update(cost_high_inr=0),
    lambda c: c["upgrades"][0].pop("cost_basis"),
    lambda c: c["upgrades"][0].pop("cost_provenance"),
    lambda c: c["upgrades"][1].update(id="UPG-001"),
])
def test_bad_upgrade_catalogue_is_rejected(tmp_path, mutate):
    catalogue = copy.deepcopy(UPGRADES)
    mutate(catalogue)
    with pytest.raises(loader.ProvenanceError):
        loader.load_upgrades(write(tmp_path, catalogue, "upgrades.json"))


def test_end_to_end_run_is_deterministic_and_leaves_the_graph_alone():
    graph = loader.load_corridor()
    before = nx.node_link_data(graph, edges="edges")
    first = cascade_engine.evaluate(graph, storm(graph)).as_dict()
    second = cascade_engine.evaluate(loader.load_corridor(), storm(graph)).as_dict()
    assert first == second
    assert nx.node_link_data(graph, edges="edges") == before
    assert first["drain_overflow_m3"], "a 60 mm storm overflows the synthetic drains"
    assert first["service_loss"] > 0


def test_no_rain_loses_nothing():
    graph = loader.load_corridor()
    result = cascade_engine.evaluate(graph, storm(graph, 0.0))
    assert result.service_loss == 0 and not result.blocked_roads and not result.drain_overflow_m3
