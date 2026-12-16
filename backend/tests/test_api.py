import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.main import app  # noqa: E402
from app.optimiser import select_upgrades  # noqa: E402

client = TestClient(app)


def load(name):
    return json.loads((ROOT / "contracts" / name).read_text(encoding="utf-8"))


REQUEST_SCHEMA = load("simulate-request.schema.json")
RESPONSE_SCHEMA = load("simulate-response.schema.json")
REGISTRY = Registry().with_resources(
    [(s["$id"], Resource.from_contents(s)) for s in (REQUEST_SCHEMA, RESPONSE_SCHEMA)]
)


def request(depth=60, duration=1, budget=3_000_000, **rain):
    return {
        "area_id": "synthetic_corridor_01",
        "rainfall": {"rain_depth_mm": depth, "duration_hours": duration,
                     "source_class": "USER_ASSUMPTION", **rain},
        "budget_inr": budget,
    }


def run(**kwargs):
    response = client.post("/api/simulate", json=request(**kwargs))
    assert response.status_code == 200, response.text
    body = response.json()
    Draft202012Validator(RESPONSE_SCHEMA, registry=REGISTRY).validate(body)
    return body


def metrics(body, side):
    return {m["key"]: m[side] for m in body["comparison"]}


@pytest.mark.parametrize("kwargs", [
    {}, {"depth": 0}, {"depth": 500, "duration": 0.25}, {"budget": 0},
    {"runoff_coefficient": 0}, {"runoff_coefficient": 1},
])
def test_response_matches_contract_across_input_range(kwargs):
    body = run(**kwargs)
    assert body["request"] == request(**kwargs)
    assert body["intervention"]["spent_inr"] <= body["request"]["budget_inr"]


def test_rainfall_changes_the_result():
    assert metrics(run(depth=10), "baseline")["service_loss"] == 0
    assert metrics(run(depth=60), "baseline")["service_loss"] == 16


def test_budget_changes_the_selection():
    assert run(budget=0)["after"]["upgrade_ids"] == []
    assert run(budget=3_000_000)["after"]["upgrade_ids"] == ["upgrade_D2"]
    # both fit, but upgrading both moves the overflow to Drain 3 and cuts off the entrance
    assert run(budget=4_500_000)["after"]["upgrade_ids"] == ["upgrade_D2"]


def test_same_input_gives_same_result():
    assert run() == run()


def test_saved_example_is_what_the_backend_returns():
    saved = load("simulate-mock-response.json")
    assert client.post("/api/simulate", json=load("simulate-mock-request.json")).json() == saved


@pytest.mark.parametrize("payload, field", [
    (request(depth=-1), "rainfall.rain_depth_mm"),
    (request(depth=501), "rainfall.rain_depth_mm"),
    (request(depth="60"), "rainfall.rain_depth_mm"),
    (request(duration=0), "rainfall.duration_hours"),
    (request(budget=-5), "budget_inr"),
    (request(runoff_coefficient=1.2), "rainfall.runoff_coefficient"),
    ({**request(), "area_id": "elsewhere"}, "area_id"),
    ({**request(), "upgrade_ids": ["nope"]}, "upgrade_ids"),
    ({**request(), "upgrade_ids": ["upgrade_D1", "upgrade_D2"]}, "upgrade_ids"),
    ({**request(), "upgrade_ids": ["upgrade_D1", "upgrade_D1"]}, "upgrade_ids"),
    ({**request(), "temperature_c": 40}, "temperature_c"),
    ({**request(), "extra": 1}, "extra"),
])
def test_invalid_input_is_rejected(payload, field):
    response = client.post("/api/simulate", json=payload)
    assert response.status_code == 422
    body = response.json()
    assert body["error_code"] == "INVALID_REQUEST" and body["request_id"]
    assert field in body["field_errors"]


def test_nan_is_rejected():
    text = json.dumps(request()).replace('"rain_depth_mm": 60', '"rain_depth_mm": NaN')
    response = client.post("/api/simulate", content=text, headers={"Content-Type": "application/json"})
    assert response.status_code == 422


def test_optimiser_prefers_cheaper_set_when_no_better():
    selection = select_upgrades({"a": 5, "b": 1}, 10, lambda chosen: (0,))
    assert selection.upgrade_ids == set()
