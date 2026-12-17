"""City endpoints: contract, scope, repeatability, immutability and provenance."""

import json
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator

from app import city
from app.main import app

CONTRACTS = Path(__file__).resolve().parents[2] / "contracts"
client = TestClient(app)


def schema(name):
    return Draft202012Validator(json.loads((CONTRACTS / name).read_text(encoding="utf-8")))


@pytest.fixture(autouse=True)
def run_store(tmp_path, monkeypatch):
    monkeypatch.setenv(city.RUNS_VARIABLE, str(tmp_path / "runs.sqlite"))
    return tmp_path / "runs.sqlite"


def simulate(**values):
    body = {"catchment_id": "c004", "rain_depth_mm": 30.0, **values}
    return client.post("/api/v1/city/simulate", json=body)


def test_catalogue_matches_the_contract():
    body = client.get("/api/v1/city/catchments").json()
    schema("city-catchments-response.schema.json").validate(body)
    assert body["catchments"][0]["catchment_id"] == "c001" and len(body["catchments"]) > 100


def test_a_run_matches_the_contract_and_stays_in_scope():
    response = simulate()
    assert response.status_code == 200
    body = response.json()
    schema("city-simulate-response.schema.json").validate(body)
    schema("city-simulate-request.schema.json").validate(body["request"])
    listed = {c["catchment_id"]: c for c in client.get("/api/v1/city/catchments").json()["catchments"]}
    assert body["scope"]["drains"] == listed["c004"]["drains"]
    assert body["scope"]["facilities"] == listed["c004"]["facilities"]
    assert all(d["asset_id"].startswith("dr_c004_") for d in body["affected"]["drains"])
    assert body["summary"]["overflowing_drains"] == len(body["affected"]["drains"]) > 0
    assert 0 < body["provenance_summary"]["user_assumption_share"] < 1
    assert not any(c["asset_id"] == "rd_gateway" for c in body["choke_points"])
    labels = [c["label"] for c in body["choke_points"]]
    assert len(set(labels)) == len(labels) and "Substation" not in labels


def test_dry_weather_loses_nothing():
    body = simulate(rain_depth_mm=0.0).json()
    assert body["summary"]["facilities_lost"] == 0 and body["summary"]["blocked_roads"] == 0


def test_same_request_gives_the_same_run_and_it_is_kept():
    first, second = simulate().json(), simulate().json()
    assert first == second
    assert client.get(f"/api/v1/city/runs/{first['run_id']}").json() == first
    assert simulate(rain_depth_mm=40.0).json()["run_id"] != first["run_id"]


def test_stored_runs_cannot_be_changed(run_store):
    simulate()
    db = sqlite3.connect(run_store)
    for statement in ("UPDATE runs SET result = '{}'", "DELETE FROM runs"):
        with pytest.raises(sqlite3.IntegrityError, match="immutable"):
            db.execute(statement)
    db.close()


@pytest.mark.parametrize("body, status", [
    ({"catchment_id": "c999", "rain_depth_mm": 30}, 404),
    ({"catchment_id": "c004", "rain_depth_mm": 30, "upstream_of": "dr_c001_00001"}, 404),
    ({"catchment_id": "c004", "rain_depth_mm": -1}, 422),
    ({"catchment_id": "c004; drop", "rain_depth_mm": 30}, 422),
])
def test_bad_requests_are_refused(body, status):
    assert client.post("/api/v1/city/simulate", json=body).status_code == status


def test_the_ledger_and_unknown_ids():
    body = client.get("/api/v1/city/catchments/c004/provenance").json()
    assert body["total_values"] == sum(body["counts"].values()) > 0
    assert client.get("/api/v1/city/catchments/c999/provenance").status_code == 404
    assert client.get("/api/v1/city/runs/city_nothing").status_code == 404


def test_the_corridor_result_reports_its_assumption_share():
    body = client.post("/api/simulate", json={
        "area_id": "koramangala_80ft_real", "budget_inr": 0,
        "rainfall": {"rain_depth_mm": 30, "duration_hours": 1, "source_class": "USER_ASSUMPTION"}}).json()
    summary = body["provenance_summary"]
    assert summary["total_values"] == sum(summary["counts"].values())
    assert 0.3 < summary["user_assumption_share"] < 0.9
