"""Areas opened from the city map: built on demand, simulated like any dataset, drawn in 3D."""

import json
from pathlib import Path

from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from app import areas
from app.datasets import DATASETS
from app.main import app

CONTRACTS = Path(__file__).resolve().parents[2] / "contracts"
client = TestClient(app)
AREA = "area_dr_c001_00186"  # near Junnasandra Road: two road points flood at 30 mm
NOWHERE = "area_dr_c001_00009"  # a mapped drain with no facility near it


def schema(name):
    return json.loads((CONTRACTS / name).read_text(encoding="utf-8"))


def response_validator():
    request, response = schema("simulate-request.schema.json"), schema("simulate-response.schema.json")
    registry = Registry().with_resources(
        [(s["$id"], Resource.from_contents(s)) for s in (request, response)])
    return Draft202012Validator(response, registry=registry)


def run(**values):
    area = client.get(f"/api/v1/areas/{AREA}").json()
    body = {"area_id": AREA, "budget_inr": area["default_budget_inr"],
            "rainfall": {"rain_depth_mm": 30, "duration_hours": 1, "source_class": "USER_ASSUMPTION"},
            **values}
    return client.post("/api/simulate", json=body)


def test_an_area_is_described_like_a_registered_dataset_but_not_listed():
    area = client.get(f"/api/v1/areas/{AREA}").json()
    listed = client.get("/api/v1/areas").json()
    Draft202012Validator(schema("areas-response.schema.json")).validate({**listed, "areas": [area]})
    assert [a["area_id"] for a in listed["areas"]] == ["koramangala_80ft_real"]
    assert 1 <= len(area["upgrades"]) <= 12  # small enough to search every plan
    assert any(u["category"] == "nature_based" for u in area["upgrades"])


def test_it_simulates_and_its_upgrades_have_an_effect():
    response = run()
    assert response.status_code == 200
    body = response.json()
    response_validator().validate(body)
    loss = next(m for m in body["comparison"] if m["key"] == "service_loss")
    assert loss["baseline"] > loss["after"]
    assert any("cut automatically" in text for text in body["limitations"])
    kinds = [a["kind"] for a in body["network"]["assets"]]
    assert kinds.count("facility") <= 8 and kinds.count("drain") <= 10 and len(kinds) < 60


def test_the_same_area_is_built_the_same_way_again():
    first = run().json()
    for cached in (areas._built, areas.dataset, areas.scene):
        cached.cache_clear()
    assert run().json() == first


def test_the_scene_matches_the_contract_and_the_network():
    scene = client.get(f"/api/v1/areas/{AREA}/scene").json()
    Draft202012Validator(schema("area-scene.schema.json")).validate(scene)
    network = DATASETS[AREA].network_block()
    roads = {f"{link['from']}|{link['to']}" for link in network["links"] if link["kind"] == "road"}
    assert set(scene["roadPaths"]) <= roads | {"|".join(reversed(key.split("|"))) for key in roads}
    assert len(scene["buildings"]) > 100 and scene["streets"] and scene["drains"]
    assert any("d" in building for building in scene["buildings"])


def test_places_with_no_area_are_refused():
    for area_id in (NOWHERE, "area_dr_c999_00001", "area_nonsense", "no_such_area"):
        assert client.get(f"/api/v1/areas/{area_id}").status_code == 404
        assert client.get(f"/api/v1/areas/{area_id}/scene").status_code == 404
    assert run(area_id=NOWHERE).status_code == 422


def test_the_report_finds_a_route_and_lists_only_roads_as_blocked_by_drains():
    body = run().json()
    kinds = {a["asset_id"]: a["kind"] for a in body["network"]["assets"]}
    blocked = [d for d in body["dependencies"] if d["type"] == "road_drain"]
    assert blocked and all(kinds[d["source"]] == "drain" and kinds[d["destination"]] == "road" for d in blocked)
    hospitals = [a for a in body["network"]["assets"] if a["code"] == "Hospital"]
    assert not hospitals or body["accessibility"]["baseline"]["ambulance_route"] is not None


def test_no_two_assets_are_drawn_on_top_of_each_other():
    assets = run().json()["network"]["assets"]
    for i, a in enumerate(assets):
        for b in assets[i + 1:]:
            assert abs(a["x"] - b["x"]) >= 90 or abs(a["y"] - b["y"]) >= 50, (a["label"], b["label"])
