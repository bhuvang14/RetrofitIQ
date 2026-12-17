"""The city store: catchment extraction, routing scope, spatial lookup, provenance."""

from __future__ import annotations

import sqlite3

import networkx as nx
import pytest

from geospatial import city_store, loader
from src import cascade_engine, hazard_model

STORM = hazard_model.Hazard(rain_depth_mm=30.0)


@pytest.fixture(scope="module")
def db():
    connection = city_store.open_store()
    yield connection
    connection.close()


@pytest.fixture(scope="module")
def mid_sized(db):
    return next(c for c in city_store.list_catchments(db) if 20 <= c["drains"] <= 80)["catchment_id"]


def graph_of(payload, tmp_path):
    import json
    path = tmp_path / "c.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return loader.load_corridor(path)  # validates provenance on the way in


def test_the_city_is_stored(db):
    rows = city_store.list_catchments(db)
    assert len(rows) > 100
    assert sum(r["drains"] for r in rows) > 3000
    assert sum(r["tertiary_lines"] for r in rows) > 3000
    # tertiary drains are context only, never nodes
    assert db.execute("SELECT count(*) FROM drain_nodes").fetchone()[0] == sum(r["drains"] for r in rows)


def test_a_catchment_loads_with_full_provenance(db, mid_sized, tmp_path):
    graph = graph_of(city_store.extract(db, mid_sized), tmp_path)
    for node, data in graph.nodes(data=True):
        assert set(data) <= set(graph.graph["provenance"][node]), node


def test_scope_is_one_catchment(db, mid_sized):
    payload = city_store.extract(db, mid_sized)
    drains = {n["id"] for n in payload["nodes"] if n["layer"] == "drainage"}
    assert drains and all(d.startswith(f"dr_{mid_sized}_") for d in drains)
    total = db.execute("SELECT count(*) FROM assets").fetchone()[0]
    assert len(payload["nodes"]) < total / 5  # the city is never loaded for one run


def test_upstream_closure_routes_the_same_as_the_whole_catchment(db, mid_sized, tmp_path):
    whole = graph_of(city_store.extract(db, mid_sized), tmp_path)
    full = hazard_model.route_drainage(hazard_model.network_from_graph(whole), STORM)
    fed = [n for n, d in whole.nodes(data=True) if d["layer"] == "drainage" and d["upstream"]]
    outfalls = {n for n, d in whole.nodes(data=True) if d["layer"] == "drainage" and not d["downstream"]}
    drain = sorted(set(fed) - outfalls)[len(set(fed) - outfalls) // 2]

    closure = city_store.upstream_closure(db, drain)
    part = graph_of(city_store.extract(db, mid_sized, upstream_of=drain), tmp_path)
    partial = hazard_model.route_drainage(hazard_model.network_from_graph(part), STORM)
    assert set(partial.drains) == set(closure) and len(closure) < len(full.drains)
    for name in closure:
        assert partial.drains[name].inflow_m3 == pytest.approx(full.drains[name].inflow_m3)

    chain = city_store.downstream_chain(db, drain)
    assert chain and chain[0] == whole.nodes[drain]["downstream"] and chain[-1] in outfalls


def test_no_facility_is_cut_off_without_rain(db, mid_sized, tmp_path):
    graph = graph_of(city_store.extract(db, mid_sized), tmp_path)
    dry = cascade_engine.evaluate(graph, hazard_model.Hazard(rain_depth_mm=0.0))
    assert not dry.unreachable_facilities


def test_fast_scoring_matches_on_a_real_catchment(db, mid_sized, tmp_path):
    graph = graph_of(city_store.extract(db, mid_sized), tmp_path)
    assert cascade_engine.cascade_scores(graph, STORM) == \
        cascade_engine.cascade_scores_by_rerun(graph, STORM)


def test_unknown_catchment_and_foreign_drain_are_refused(db, mid_sized):
    with pytest.raises(city_store.UnknownCatchment):
        city_store.extract(db, "c999")
    with pytest.raises(city_store.UnknownCatchment):
        city_store.extract(db, mid_sized, upstream_of="dr_nowhere")


def test_spatial_lookup_finds_the_corridor_catchment(db):
    assert "c001" in city_store.catchments_in(db, 12.9305, 77.6215, 12.9415, 77.6285)
    assert city_store.catchments_in(db, 10.0, 70.0, 10.1, 70.1) == []


def test_the_store_is_read_only(db):
    with pytest.raises(sqlite3.OperationalError):
        db.execute("DELETE FROM drain_nodes")


def test_road_analysis_was_precomputed(db):
    roads = nx.Graph((r[0], r[1]) for r in db.execute("SELECT source, target FROM road_segments"))
    assert db.execute("SELECT count(*) FROM road_bridges").fetchone()[0] == len(list(nx.bridges(roads)))
    assert db.execute("SELECT count(*) FROM road_betweenness").fetchone()[0] == roads.number_of_nodes()
