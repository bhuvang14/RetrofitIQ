"""Precomputed scoring must equal re-running the cascade for every asset."""

from __future__ import annotations

import random

import networkx as nx
import pytest

from geospatial import loader
from src import cascade_engine, hazard_model, topology

from . import network_fixture

STORM = hazard_model.Hazard(rain_depth_mm=30.0)


def assert_same(network, upgrades=()):
    fast = cascade_engine.cascade_scores(network, STORM, upgrades)
    slow = cascade_engine.cascade_scores_by_rerun(network, STORM, upgrades)
    assert fast == slow  # exact, not approximate
    return slow


def upgrade_names(network):
    resolved = cascade_engine._resolve_network(network)
    return sorted(set(resolved.drain_upgrades.values()) | set(resolved.infrastructure_upgrades.values()))


@pytest.mark.parametrize("build", [network_fixture.base_graph, network_fixture.graph_with_empty_roads,
                                   loader.load_corridor,
                                   lambda: loader.load_corridor(loader.GEOSPATIAL_DIR / "koramangala_80ft_real.json")],
                         ids=["fixture", "blocked_outlet", "synthetic_corridor", "real_corridor"])
def test_same_scores_on_every_dataset(build):
    graph = build()
    assert_same(graph)
    assert_same(graph, upgrade_names(graph))


def random_network(seed: int) -> nx.Graph:
    """A looped road graph with drains, substations and facilities."""
    rng = random.Random(seed)
    graph = nx.Graph()
    roads = [f"rd_{i:02d}" for i in range(rng.randint(3, 25))]
    drains = [f"dr_{i}" for i in range(rng.randint(1, 6))]
    power = [f"pw_{i}" for i in range(rng.randint(1, 3))]
    for i, name in enumerate(drains):
        graph.add_node(name, layer="drainage", capacity_m3s=0.1, storage_m3=5.0, area_ha=1.0,
                       downstream=drains[i + 1] if i + 1 < len(drains) else None,
                       upgrade=f"U-{name}" if rng.random() < 0.3 else None)
    for name in roads:
        linked = rng.choice(drains) if rng.random() < 0.6 else None
        graph.add_node(name, layer="road", drain=linked)
    for name in power:
        offline = rng.random() < 0.15
        graph.add_node(name, layer="power", capacity_mw=5.0, load_mw=2.0, offline=offline,
                       upgrade=f"U-{name}" if rng.random() < 0.3 else None)
    for i in range(1, len(roads)):  # mostly connected, sometimes not
        if rng.random() < 0.95:
            graph.add_edge(roads[i], roads[rng.randrange(i)], kind="road")
    for _ in range(rng.randint(0, len(roads))):
        a, b = rng.sample(roads, 2)
        graph.add_edge(a, b, kind="road")
    for i in range(rng.randint(1, 6)):
        facility = f"f_{i}"
        road = rng.choice(roads)
        graph.add_node(facility, layer="critical_service", service_type="clinic",
                       priority_weight=rng.choice([6.0, 8.0, 10.0]), road=road,
                       power=rng.choice(power), drain=rng.choice(drains))
        graph.add_edge(road, facility, kind="access")
        graph.add_edge(facility, graph.nodes[facility]["power"], link="power")
    graph.add_edge(roads[0], roads[1], kind="road", entry=True)
    return graph


def test_same_scores_on_random_networks():
    nonzero = 0
    for seed in range(300):
        graph = random_network(seed)
        try:
            nonzero += sum(v > 0 for v in assert_same(graph).values())
            assert_same(graph, upgrade_names(graph))
        except AssertionError:
            raise AssertionError(f"scores differ for seed {seed}")
    assert nonzero > 500  # the comparison exercised real cut-offs, not only zeros


def test_blocking_the_entry_cuts_off_everything_else():
    paths = topology.build("a", ["a", "b", "c", "island"], [("a", "b"), ("b", "c")])
    assert paths.cut_off_by("a") == {"b", "c"}
    assert paths.cut_off_by("b") == {"b", "c"}
    assert paths.cut_off_by("island") == set()
    assert paths.reachable_without({"b"}) == {"a"}


def test_no_entry_means_no_topology():
    assert topology.build(None, ["a"], []) is None
