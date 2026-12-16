"""The response says how the plan was searched for."""

from fastapi.testclient import TestClient

from app.main import app
from app.engine import config

REQUEST = {"area_id": "koramangala_80ft_real", "budget_inr": 50_000_000,
           "rainfall": {"rain_depth_mm": 30, "duration_hours": 1, "source_class": "USER_ASSUMPTION"}}


def post(**extra):
    return TestClient(app).post("/api/simulate", json={**REQUEST, **extra}).json()["intervention"]


def test_small_catalogues_are_searched_exhaustively():
    found = post()
    assert found["selection_method"] == found["optimiser_method"] == "ADAPTATION_SIM_EXHAUSTIVE"
    assert post(upgrade_ids=[])["optimiser_method"] == "ADAPTATION_SIM_EXHAUSTIVE"


def test_large_catalogues_switch_to_greedy_and_say_so(monkeypatch):
    monkeypatch.setattr(config, "MAX_EXACT_UPGRADES", 3)
    found = post()
    assert found["selection_method"] == found["optimiser_method"] == "ADAPTATION_SIM_GREEDY"
