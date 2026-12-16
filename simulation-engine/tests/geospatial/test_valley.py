"""The Koramangala-Challaghatta valley network: size, labels, topology, repeatability."""

from __future__ import annotations

import copy
import json

import networkx as nx
import pytest

from geospatial import build_valley, loader
from src import cascade_engine, hazard_model

PATHS = [build_valley.OUTPUT / name for name in build_valley.FILES]
STORM = hazard_model.Hazard(rain_depth_mm=30.0)


@pytest.fixture(scope="module")
def graph():
    return loader.load_corridor(PATHS)


@pytest.fixture(scope="module")
def network():
    return loader.load_network(PATHS)


def test_size_and_layers(graph):
    counts = {}
    for _node, data in graph.nodes(data=True):
        counts[data["layer"]] = counts.get(data["layer"], 0) + 1
    assert 1_000 <= graph.number_of_nodes() <= 20_000
    assert counts["drainage"] > 500 and counts["road"] > 500
    assert counts["critical_service"] > 20 and counts["power"] > 0


def test_every_value_has_a_provenance_class(graph):
    for node, data in graph.nodes(data=True):
        labels = graph.graph["provenance"][node]
        assert set(data) <= set(labels), node
        assert set(labels.values()) <= set(loader.PROVENANCE_CLASSES)
    for a, b, data in graph.edges(data=True):
        labels = (graph.graph["edge_provenance"].get(f"{a}->{b}")
                  or graph.graph["edge_provenance"][f"{b}->{a}"])
        assert set(data) <= set(labels), (a, b)


def test_hydraulic_values_are_not_presented_as_sourced(graph):
    for node, data in graph.nodes(data=True):
        if data["layer"] == "drainage":
            labels = graph.graph["provenance"][node]
            for key in ("capacity_m3s", "storage_m3", "area_ha", "downstream"):
                assert labels[key] == "USER_ASSUMPTION", (node, key)
            assert labels["lat"] == labels["lon"] == "REAL_SOURCE_GEOMETRY"


def _copies(tmp_path, change):
    parts = [json.loads(path.read_text(encoding="utf-8")) for path in PATHS]
    change(parts)
    paths = []
    for name, part in zip(build_valley.FILES, parts):
        paths.append(tmp_path / name)
        paths[-1].write_text(json.dumps(part), encoding="utf-8")
    return paths


@pytest.mark.parametrize("index", range(len(PATHS)))
def test_loader_refuses_an_unlabelled_value_in_any_file(tmp_path, index):
    def strip(parts):
        item = next(n for n in parts[index]["nodes"] if n["attributes"])
        del item["provenance"][next(iter(item["attributes"]))]

    with pytest.raises(loader.ProvenanceError, match="not labelled"):
        loader.load_corridor(_copies(tmp_path, strip))


def test_loader_refuses_a_node_declared_in_two_files(tmp_path):
    def duplicate(parts):
        parts[2]["nodes"].append(copy.deepcopy(parts[1]["nodes"][0]))

    with pytest.raises(loader.ProvenanceError, match="declared twice"):
        loader.load_corridor(_copies(tmp_path, duplicate))


def test_loader_refuses_an_edge_to_a_missing_node(tmp_path):
    with pytest.raises(loader.ProvenanceError, match="not a declared node"):
        loader.load_corridor(_copies(tmp_path, lambda parts: parts[0]["nodes"].pop(1)))  # a road point


def test_every_drain_is_routed_and_the_water_balances(network):
    result = hazard_model.route_drainage(network, STORM)
    position = {name: i for i, name in enumerate(result.drain_order)}
    assert len(position) == len(network.drains)
    for name, drain in network.drains.items():
        if drain.downstream:
            assert position[name] < position[drain.downstream]
    assert result.mass_balance_residual_m3 == pytest.approx(0.0, abs=1e-3)
    # nothing is lost between drains: all runoff is stored, spilled or leaves the network
    assert result.total_runoff_volume_m3 == pytest.approx(
        result.total_stored_m3 + result.total_overflow_m3 + result.draining_out_of_system_m3)


def test_reachability_starts_at_the_gateway(network):
    assert network.entry_node == build_valley.GATEWAY
    dry = cascade_engine.evaluate(network, hazard_model.Hazard(rain_depth_mm=0.0))
    assert build_valley.GATEWAY in dry.reachable_nodes
    assert not dry.unreachable_facilities


def test_a_cut_up_road_network_is_refused():
    roads = nx.Graph()
    roads.add_edge(1, 2, length=100.0, name="a")
    roads.add_edge(3, 4, length=100.0, name="b")
    with pytest.raises(SystemExit, match="only 50%"):
        build_valley.simplify_roads(roads, set())


def test_runs_are_repeatable(network):
    first = cascade_engine.evaluate(network, STORM).as_dict()
    second = cascade_engine.evaluate(loader.load_network(PATHS), STORM).as_dict()
    assert json.dumps(first, sort_keys=True, default=str) == json.dumps(second, sort_keys=True, default=str)


def test_corridor_still_loads_as_one_file():
    path = loader.GEOSPATIAL_DIR / "koramangala_80ft_real.json"
    assert loader.load_corridor(path).number_of_nodes() == loader.load_corridor([path]).number_of_nodes()
