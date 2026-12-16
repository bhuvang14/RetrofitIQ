"""The API must report exactly what the engine computes."""

import json

import pytest
from jsonschema import Draft202012Validator

from test_api import REGISTRY, RESPONSE_SCHEMA, ROOT, client, load, request

from app import simulate as service
from app.datasets import DATASETS
from app.engine import adaptation_sim, cascade_engine, hazard_model


def post(payload):
    response = client.post("/api/simulate", json=payload)
    assert response.status_code == 200, response.text
    body = response.json()
    Draft202012Validator(RESPONSE_SCHEMA, registry=REGISTRY).validate(body)
    return body


def direct(area_id, depth, upgrades=()):
    hazard = hazard_model.Hazard(rain_depth_mm=depth, duration_hours=1, runoff_coefficient=0.7)
    return cascade_engine.evaluate(DATASETS[area_id].build_graph(), hazard, upgrades=set(upgrades))


@pytest.mark.parametrize("area_id", list(DATASETS))
@pytest.mark.parametrize("depth", [0, 25, 60, 150])
def test_response_matches_a_direct_engine_run(area_id, depth):
    body = post({**request(depth=depth, runoff_coefficient=0.7), "area_id": area_id, "budget_inr": 0})
    result = direct(area_id, depth)
    frames = body["baseline"]["frames"]
    drains, final = frames[1]["assets"], frames[3]["assets"]

    for name, state in result.drain_states.items():
        assert drains[name]["state"] == state
        assert drains[name]["overflow_m3"] == pytest.approx(result.drain_overflow_m3.get(name, 0.0), abs=1e-3)
    for name, state in result.power_states.items():
        assert drains[name]["state"] == state
    for name in result.stopped_pumps:
        assert "pump stopped (no power)" in drains[name]["reasons"]
    assert {k for k, v in final.items() if v["state"] == "blocked"} == result.blocked_roads
    assert {k for k, v in final.items() if v["state"] == "lost"} == result.lost_facilities
    service_loss = next(m for m in body["comparison"] if m["key"] == "service_loss")
    assert service_loss["baseline"] == result.service_loss
    assert [f["step"] for f in frames] == list(cascade_engine.EVALUATION_STEPS)


def test_chosen_upgrades_are_the_ones_run():
    body = post({**request(budget=4_500_000), "upgrade_ids": ["upgrade_D1", "upgrade_D2"]})
    assert body["after"]["upgrade_ids"] == ["upgrade_D1", "upgrade_D2"]
    assert body["intervention"]["selection_method"] == "USER_SELECTED"
    result = direct("synthetic_corridor_01", 60, ["upgrade_D1", "upgrade_D2"])
    after = next(m for m in body["comparison"] if m["key"] == "service_loss")["after"]
    assert after == result.service_loss


def test_empty_choice_runs_no_upgrades():
    body = post({**request(), "upgrade_ids": []})
    assert body["after"]["upgrade_ids"] == []
    assert body["after"]["frames"] == body["baseline"]["frames"]


def test_power_failure_dataset_reports_stopped_pump_and_substation():
    body = post({**request(depth=25), "area_id": "engine_fixture_power_failure", "budget_inr": 0})
    assets = body["baseline"]["frames"][1]["assets"]
    assert assets["P1"]["state"] == "failed"
    assert "pump stopped (no power)" in assets["D1"]["reasons"]
    assert assets["D1"]["utilisation"] is None  # infinite in the engine; JSON has none


def test_datasets_endpoint_matches_its_schema():
    body = client.get("/api/v1/areas").json()
    Draft202012Validator(load("areas-response.schema.json")).validate(body)
    assert [a["area_id"] for a in body["areas"]] == ["koramangala_80ft_real"]


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_engine_failure_returns_safe_error(monkeypatch):
    def boom(*_args, **_kwargs):
        raise RuntimeError("secret internal detail")

    monkeypatch.setattr(service.report.cascade_engine, "evaluate", boom)
    response = client.post("/api/simulate", json=request())
    assert response.status_code == 500
    assert response.json()["error_code"] == "SIMULATION_FAILED"
    assert "secret" not in response.text


def test_malformed_json_is_rejected():
    response = client.post("/api/simulate", content="{not json",
                           headers={"Content-Type": "application/json"})
    assert response.status_code == 422


@pytest.mark.parametrize("depth", [10, 60, 90, 150])
@pytest.mark.parametrize("budget", [0, 2_000_000, 3_000_000, 4_500_000])
def test_automatic_choice_is_the_optimisers_choice(depth, budget):
    body = post(request(depth=depth, budget=budget, runoff_coefficient=0.7))
    dataset = DATASETS["synthetic_corridor_01"]
    catalogue = [adaptation_sim.Upgrade(uid, cost, (target,)) for uid, target, _l, cost in dataset.upgrades]
    hazard = hazard_model.Hazard(rain_depth_mm=depth, duration_hours=1, runoff_coefficient=0.7)
    expected = adaptation_sim.optimise_upgrades(dataset.build_graph(), hazard, catalogue, budget)

    assert body["intervention"]["selection_method"] == "ADAPTATION_SIM_EXHAUSTIVE"
    assert body["after"]["upgrade_ids"] == list(expected.upgrades)
    assert body["intervention"]["spent_inr"] == expected.cost
    after = next(m for m in body["comparison"] if m["key"] == "service_loss")["after"]
    assert after == expected.service_loss
