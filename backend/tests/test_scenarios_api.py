"""Rain, heat, wind, air quality and sensitivity through the real API."""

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

client = TestClient(app)


def load(name):
    return json.loads((ROOT / "contracts" / name).read_text(encoding="utf-8"))


REQUEST_SCHEMA = load("simulate-request.schema.json")
RESPONSE_SCHEMA = load("simulate-response.schema.json")
REGISTRY = Registry().with_resources(
    [(s["$id"], Resource.from_contents(s)) for s in (REQUEST_SCHEMA, RESPONSE_SCHEMA)])
AREA = "koramangala_80ft_synthetic"


def request(depth=20, budget=6_000_000, **extra):
    return {"area_id": AREA, "budget_inr": budget,
            "rainfall": {"rain_depth_mm": depth, "duration_hours": 1, "source_class": "USER_ASSUMPTION"},
            **extra}


def post(path, body):
    response = client.post(path, json=body)
    assert response.status_code == 200, response.text
    return response.json()


def run(**kwargs):
    body = request(**kwargs)
    Draft202012Validator(REQUEST_SCHEMA, registry=REGISTRY).validate(body)
    result = post("/api/simulate", body)
    Draft202012Validator(RESPONSE_SCHEMA, registry=REGISTRY).validate(result)
    return result


def metric(result, key, side="baseline"):
    return next(m[side] for m in result["comparison"] if m["key"] == key)


SCENARIOS = {
    "rain": {},
    "heat": {"depth": 0, "temperature_c": 46},
    "combined": {"temperature_c": 46},
    "storm": {"depth": 25, "wind_speed_kmh": 80, "preset": "storm"},
    "hot_still": {"depth": 0, "temperature_c": 46, "wind_speed_kmh": 5, "aqi": 250,
                  "preset": "hot_still_day"},
}


@pytest.mark.parametrize("name", SCENARIOS)
@pytest.mark.parametrize("budget", [0, 6_000_000])
def test_each_scenario_with_and_without_a_budget(name, budget):
    result = run(budget=budget, **SCENARIOS[name])
    intervention = result["intervention"]
    assert intervention["spent_inr"] <= budget
    assert metric(result, "service_loss", "after") <= metric(result, "service_loss")
    if budget == 0:
        assert result["after"]["upgrade_ids"] == []
        assert result["drainage"]["after"] == result["drainage"]["baseline"]
    for strategy in result["strategies"]:
        assert strategy["cost_inr"] <= budget
        assert strategy["benefit"] == strategy["service_loss_baseline"] - strategy["service_loss_after"]


@pytest.mark.parametrize("name", SCENARIOS)
def test_same_request_gives_the_same_result(name):
    assert run(**SCENARIOS[name]) == run(**SCENARIOS[name])


def test_active_hazards_follow_the_inputs():
    assert run()["active_hazards"] == ["rainfall"]
    assert run(**SCENARIOS["heat"])["active_hazards"] == ["heat"]
    assert run(**SCENARIOS["storm"])["active_hazards"] == ["rainfall", "wind"]
    assert run(**SCENARIOS["hot_still"])["active_hazards"] == ["heat", "wind", "air_quality"]
    assert run(temperature_c=None, wind_speed_kmh=None, aqi=None)["active_hazards"] == ["rainfall"]


def test_upgrades_restore_services_lost_to_heat():
    result = run(**SCENARIOS["heat"])
    assert result["after"]["upgrade_ids"] == ["UPG-005", "UPG-006"]
    assert metric(result, "service_loss") == 33
    assert metric(result, "service_loss", "after") == 0


def test_wind_changes_a_visible_result():
    calm, windy = run(depth=25), run(depth=25, wind_speed_kmh=80)
    assert metric(windy, "overflow_volume_m3") > metric(calm, "overflow_volume_m3")
    types = {e["type"] for e in windy["cascade_events"]["baseline"]}
    assert "wind" in types and not any(e["type"] == "wind" for e in calm["cascade_events"]["baseline"])


def test_air_quality_changes_indicators_only():
    clean, smoggy = run(), run(aqi=450)
    assert smoggy["indicators"]["air_quality"]["band"] == "Severe"
    assert smoggy["baseline"] == clean["baseline"]
    assert smoggy["drainage"] == clean["drainage"]
    assert metric(smoggy, "repair_crew_hours") > metric(clean, "repair_crew_hours")


def test_water_balance_holds_in_every_scenario():
    for scenario in SCENARIOS.values():
        for side in run(**scenario)["drainage"].values():
            assert side["mass_balance_residual_m3"] == pytest.approx(0, abs=1e-6)
            assert side["discharged_m3"] + side["stored_m3"] + side["overflow_m3"] == pytest.approx(
                side["runoff_volume_m3"], abs=0.01)


def test_climate_stress_test_scales_rain_by_a_fifth():
    plain, stressed = run(), run(climate_stress_test=True)
    assert metric(stressed, "runoff_volume_m3") == pytest.approx(1.2 * metric(plain, "runoff_volume_m3"))
    assert any("not a climate projection" in a for a in stressed["assumptions"])


def test_editable_assumptions_take_effect():
    assert metric(run(thresholds={"road_overflow_m3": 10000}), "blocked_road_count") == 0
    assert metric(run(drainage={"capacity_factor": 3.0}), "overflow_volume_m3") < metric(
        run(), "overflow_volume_m3")
    assert metric(run(repair_hours={"drain": 0, "road": 0, "power": 0}), "repair_crew_hours") == 0
    heavier = run(depth=30, facility_weights={"clinic": 100})
    assert metric(heavier, "service_loss") > metric(run(depth=30), "service_loss")


def test_ambulance_route_before_and_after():
    result = run(depth=30, upgrade_ids=["UPG-001", "UPG-002", "UPG-003"])
    before = result["accessibility"]["baseline"]["ambulance_route"]
    after = result["accessibility"]["after"]["ambulance_route"]
    assert before["to"] == "f_hospital" and before["path"] is None and before["blocked_on_usual_route"]
    assert after["path"] == after["usual_path"]


def test_events_only_use_declared_dependencies():
    result = run(**SCENARIOS["storm"])
    declared = {(d["source"], d["destination"], d["type"]) for d in result["dependencies"]}
    events = result["cascade_events"]["baseline"]
    assert events and {(e["source"], e["destination"], e["type"]) for e in events} <= declared


def test_choke_points_are_ranked():
    scores = [c["score"] for c in run()["choke_points"]]
    assert scores == sorted(scores, reverse=True) and scores[0] > 0


@pytest.mark.parametrize("extra, field", [
    ({"temperature_c": 99}, "temperature_c"),
    ({"wind_speed_kmh": -1}, "wind_speed_kmh"),
    ({"aqi": 501}, "aqi"),
    ({"preset": "tornado"}, "preset"),
    ({"thresholds": {"heat_stress_c": 50}}, "body"),
    ({"facility_weights": {"clinic": 1000}}, "facility_weights"),
    ({"drainage": {"capacity_factor": 0}}, "drainage.capacity_factor"),
])
def test_out_of_bounds_inputs_are_rejected(extra, field):
    response = client.post("/api/simulate", json=request(**extra))
    assert response.status_code == 422
    assert field in response.json()["field_errors"]


def test_areas_offer_the_corridor_first_with_presets_and_defaults():
    body = client.get("/api/v1/areas").json()
    schema = load("areas-response.schema.json")
    Draft202012Validator(schema).validate(body)
    assert body["areas"][0]["area_id"] == "koramangala_80ft_real"
    assert len(body["areas"][0]["upgrades"]) == 6
    assert [p["preset"] for p in body["presets"]] == ["heavy_rain", "storm", "hot_still_day"]


def test_sensitivity_reports_whether_the_choice_changes():
    body = post("/api/sensitivity", request(**SCENARIOS["storm"]))
    Draft202012Validator(load("sensitivity-response.schema.json")).validate(body)
    names = {row["parameter"] for row in body["variations"]}
    assert {"road_overflow_m3", "wind_gust_limit_kmh", "all upgrade costs", "cost of UPG-001"} <= names
    assert not any(name.startswith("heat") for name in names)
    assert body["stable"] == (not any(r["selection_changed"] for r in body["variations"]))
    assert body == post("/api/sensitivity", request(**SCENARIOS["storm"]))
