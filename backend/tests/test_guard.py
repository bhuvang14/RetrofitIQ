"""Rate limit, demo token and length caps on the copilot endpoint. No network, no key."""

import pytest
from fastapi.testclient import TestClient

from app import copilot, guard
from app.main import app

from test_copilot import SCENARIO, FakeClient, say, turn, use

client = TestClient(app)
BODY = {"question": "Which assets are most vulnerable?", "scenario": SCENARIO}


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    guard.copilot_limit.reset()
    for name in ("ANTHROPIC_API_KEY", guard.TOKEN_VARIABLE, guard.RATE_VARIABLE, copilot.TOKENS_VARIABLE):
        monkeypatch.delenv(name, raising=False)
    yield
    guard.copilot_limit.reset()


def test_without_a_token_setting_the_endpoint_is_open():
    reply = client.post("/api/copilot", json=BODY)
    assert reply.status_code == 200 and reply.json()["status"] == "unavailable"
    assert "switched off" in reply.json()["message"]
    assert client.get("/api/copilot/status").json()["token_required"] is False


def test_a_configured_token_is_required_and_the_rest_of_the_app_is_unaffected(monkeypatch):
    monkeypatch.setenv(guard.TOKEN_VARIABLE, "open-sesame")
    assert client.get("/api/copilot/status").json()["token_required"] is True
    for headers in ({}, {guard.TOKEN_HEADER: "wrong"}):
        refused = client.post("/api/copilot", json=BODY, headers=headers)
        assert refused.status_code == 401 and refused.json()["error_code"] == "DEMO_TOKEN_REQUIRED"
        assert "open-sesame" not in refused.text
    accepted = client.post("/api/copilot", json=BODY, headers={guard.TOKEN_HEADER: "open-sesame"})
    assert accepted.status_code == 200
    assert client.post("/api/simulate", json=SCENARIO).status_code == 200


def test_the_rate_limit_answers_429_with_a_wait(monkeypatch):
    monkeypatch.setenv(guard.RATE_VARIABLE, "2")
    assert [client.post("/api/copilot", json=BODY).status_code for _ in range(2)] == [200, 200]
    limited = client.post("/api/copilot", json=BODY)
    assert limited.status_code == 429 and limited.json()["error_code"] == "RATE_LIMITED"
    assert int(limited.headers["Retry-After"]) >= 1
    assert client.post("/api/simulate", json=SCENARIO).status_code == 200


def test_the_window_slides():
    now = [0.0]
    limit = guard.RateLimit(clock=lambda: now[0])
    assert [limit.retry_after("a") for _ in range(guard.DEFAULT_RATE)] == [0] * guard.DEFAULT_RATE
    assert limit.retry_after("a") > 0 and limit.retry_after("b") == 0
    now[0] = 61.0
    assert limit.retry_after("a") == 0


@pytest.mark.parametrize("value", ["", "abc", "0", "-5"])
def test_a_bad_setting_falls_back_to_the_default(monkeypatch, value):
    monkeypatch.setenv(guard.RATE_VARIABLE, value)
    assert guard.positive_int(guard.RATE_VARIABLE, 10) == 10


def test_an_over_long_question_is_rejected():
    assert client.post("/api/copilot", json={**BODY, "question": "x" * 501}).status_code == 422


def test_each_model_call_is_capped_and_the_question_has_a_total(monkeypatch):
    monkeypatch.setenv(copilot.TOKENS_VARIABLE, "100")
    spend = turn(use("get_ranked_assets", {}))
    spend.usage = type("Usage", (), {"output_tokens": 250})()
    fake = FakeClient(spend, spend, say("unreached"))
    reply = copilot.ask("Hello", SCENARIO, fake)
    assert [request["max_tokens"] for request in fake.requests] == [100, 50]
    assert reply["status"] == "error"


def test_origins_default_to_local_dev_and_can_be_configured(monkeypatch):
    monkeypatch.delenv(guard.ORIGINS_VARIABLE, raising=False)
    assert "http://localhost:5173" in guard.allowed_origins()
    monkeypatch.setenv(guard.ORIGINS_VARIABLE, " https://demo.example.app/ , *,")
    assert guard.allowed_origins() == ["https://demo.example.app"]
    monkeypatch.setenv(guard.ORIGINS_VARIABLE, "*")
    assert guard.allowed_origins() == guard.LOCAL_ORIGINS


def test_only_listed_origins_get_cors_headers():
    preflight = {"Access-Control-Request-Method": "POST"}
    allowed = client.options("/api/copilot", headers={**preflight, "Origin": "http://localhost:5173"})
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"
    other = client.options("/api/copilot", headers={**preflight, "Origin": "https://elsewhere.example"})
    assert "access-control-allow-origin" not in other.headers
