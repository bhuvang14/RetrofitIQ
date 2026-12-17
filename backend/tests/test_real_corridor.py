"""The corridor built from mapped sources: labelled honestly and usable."""

import json
import math
from pathlib import Path

import networkx as nx
import pytest
from fastapi.testclient import TestClient

from app.datasets import DATASETS, REAL_FILE
from app.main import app

ROOT = Path(__file__).resolve().parents[2]
AREA = "koramangala_80ft_real"


def corridor():
    return json.loads(REAL_FILE.read_text(encoding="utf-8"))


def body(depth=30):
    return {"area_id": AREA, "budget_inr": 50_000_000,
            "rainfall": {"rain_depth_mm": depth, "duration_hours": 1,
                         "source_class": "USER_ASSUMPTION"}}


def test_only_positions_names_and_road_connectivity_are_marked_real():
    real = {"lat", "lon", "name", "service_type", "kind"}
    data = corridor()
    for item in data["nodes"] + data["edges"]:
        for key, source in item["provenance"].items():
            if source == "REAL_SOURCE_GEOMETRY":
                assert key in real, (item.get("id"), key)
    for item in data["edges"]:
        if item["attributes"].get("kind") != "road":
            assert "REAL_SOURCE_GEOMETRY" not in item["provenance"].values()


def test_the_road_network_is_a_tree_with_no_invented_loops():
    roads = nx.Graph((e["source"], e["target"]) for e in corridor()["edges"]
                     if e["attributes"].get("kind") == "road")
    assert nx.is_tree(roads)


def test_every_source_is_recorded_in_the_manifest():
    manifest = json.loads(
        (ROOT / "simulation-engine" / "data" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["area_id"] == AREA
    for source in manifest["sources"]:
        for field in ("source_url", "publisher", "license", "retrieved_at", "sha256",
                      "limitations"):
            assert source[field]


def test_the_api_runs_it_without_calling_it_synthetic():
    response = TestClient(app).post("/api/simulate", json=body())
    assert response.status_code == 200
    result = response.json()
    assert not any("data is synthetic" in text for text in result["limitations"])
    assert not any("synthetic" in text for text in result["assumptions"])
    assert not any("synthetic" in link["assumption"] for link in result["dependencies"])
    kinds = {link["kind"]: link["provenance"] for link in result["network"]["links"]}
    assert kinds["road"] == "REAL_SOURCE_GEOMETRY"
    assert kinds["power"] == kinds["drain_flow"] == "USER_ASSUMPTION"
    loss = next(m for m in result["comparison"] if m["key"] == "service_loss")
    assert loss["after"] < loss["baseline"]


def test_it_is_the_only_dataset_the_interface_offers():
    areas = TestClient(app).get("/api/v1/areas").json()["areas"]
    assert [a["area_id"] for a in areas] == [AREA]
    assert next(iter(DATASETS)) == AREA


def test_drain_costs_are_the_published_rate_times_the_mapped_reach():
    areas = TestClient(app).get("/api/v1/areas").json()["areas"]
    options = {o["upgrade_id"]: o for o in areas[0]["upgrades"]}
    first = options["UPG-R01"]
    at = {n["id"]: n["attributes"] for n in corridor()["nodes"]}
    start, end = at["dr_sw1"], at["dr_sw2"]
    length_km = math.hypot((start["lat"] - end["lat"]) * 110.9, (start["lon"] - end["lon"]) * 108.5)
    for field, crore_per_km in (("cost_low_inr", 3.9), ("cost_inr", 10.7), ("cost_high_inr", 11.3)):
        assert first[field] == pytest.approx(length_km * crore_per_km * 1e7, abs=50_000)
    assert first["cost_provenance"] == "ESTIMATED_ATTRIBUTE"
    assert options["UPG-R06"]["cost_provenance"] == "USER_ASSUMPTION"


def test_the_plan_is_rechecked_at_low_and_high_costs():
    result = TestClient(app).post("/api/simulate", json=body()).json()
    intervention = result["intervention"]
    chosen = sorted(result["after"]["upgrade_ids"])
    low, high = intervention["cost_scenarios"]
    assert (low["key"], high["key"]) == ("low", "high")
    for case in (low, high):
        costs = {o["upgrade_id"]: o[f"cost_{case['key']}_inr"] for o in intervention["options"]}
        assert case["spent_inr"] == sum(costs[uid] for uid in case["upgrade_ids"]) <= 50_000_000
        assert case["plan_changed"] == (case["upgrade_ids"] != chosen)


def test_grey_nature_and_mixed_portfolios_are_compared():
    result = TestClient(app).post("/api/simulate", json=body()).json()
    intervention = result["intervention"]
    category = {o["upgrade_id"]: o["category"] for o in intervention["options"]}
    assert sorted(set(category.values())) == ["grey", "nature_based"]
    grey, nature, mixed = intervention["portfolios"]
    assert {category[u] for u in grey["upgrade_ids"]} <= {"grey"}
    assert {category[u] for u in nature["upgrade_ids"]} <= {"nature_based"}
    assert mixed["service_loss_after"] <= min(grey["service_loss_after"], nature["service_loss_after"])
    for plan in (grey, nature, mixed):
        assert plan["cost_inr"] <= 50_000_000
        if plan["cost_inr"]:
            assert plan["benefit_per_lakh_inr"] == pytest.approx(
                plan["benefit"] / plan["cost_inr"] * 100_000, abs=1e-4)


def test_a_chosen_nature_measure_reduces_runoff_and_can_join_a_drain_upgrade():
    response = TestClient(app).post(
        "/api/simulate", json={**body(), "upgrade_ids": ["UPG-N01", "UPG-R01"]})
    assert response.status_code == 200
    runoff = next(m for m in response.json()["comparison"] if m["key"] == "runoff_volume_m3")
    assert runoff["after"] < runoff["baseline"]


def test_equity_weighting_scales_by_assumed_people_and_keeps_the_unit():
    plain = TestClient(app).post("/api/simulate", json=body()).json()
    weighted = TestClient(app).post("/api/simulate", json={**body(), "equity_weighting": True}).json()
    assert not plain["equity"]["enabled"] and weighted["equity"]["enabled"]
    assert plain["equity"]["facilities"] == weighted["equity"]["facilities"]
    assert plain["scenario_id"] != weighted["scenario_id"]

    facilities = weighted["equity"]["facilities"]
    mean = sum(f["people_served"] for f in facilities) / len(facilities)
    for facility in facilities:
        assert facility["provenance"] == "USER_ASSUMPTION"
        assert facility["people_low"] <= facility["people_served"] <= facility["people_high"]
        assert facility["equity_weight"] == pytest.approx(
            facility["weight"] * facility["people_served"] / mean, abs=0.001)

    people = {f["asset_id"]: f for f in facilities}
    for result, key in ((plain, "weight"), (weighted, "equity_weight")):
        lost = [f["asset_id"] for f in result["accessibility"]["baseline"]["facilities"] if f["lost"]]
        metrics = {m["key"]: m for m in result["comparison"]}
        assert metrics["service_loss"]["baseline"] == pytest.approx(sum(people[n][key] for n in lost))
        assert metrics["people_affected"]["baseline"] == sum(people[n]["people_served"] for n in lost)


def test_every_upgrade_is_ranked_under_both_weightings():
    result = TestClient(app).post("/api/simulate", json=body()).json()
    ranking = result["intervention"]["ranking"]
    count = len(result["intervention"]["options"])
    assert [row["rank"] for row in ranking] == list(range(1, count + 1))
    assert sorted(row["rank_other_weighting"] for row in ranking) == list(range(1, count + 1))
    per_lakh = [row["benefit_per_lakh_inr"] for row in ranking]
    assert per_lakh == sorted(per_lakh, reverse=True)
