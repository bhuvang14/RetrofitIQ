"""The copilot, with a mocked model client. No network, no key."""

import json
from pathlib import Path
from types import SimpleNamespace as NS

import jsonschema

import pytest
from fastapi.testclient import TestClient

from app import copilot
from app.main import app

SCENARIO = {"area_id": "koramangala_80ft_synthetic",
            "rainfall": {"rain_depth_mm": 20.0, "duration_hours": 1.0, "source_class": "USER_ASSUMPTION"},
            "budget_inr": 6000000}


def use(name, arguments, identifier="tu_1"):
    return NS(type="tool_use", name=name, input=arguments, id=identifier)


def turn(*blocks, stop="tool_use"):
    return NS(content=list(blocks), stop_reason=stop)


def say(text):
    return turn(NS(type="text", text=text), stop="end_turn")


class FakeClient:
    def __init__(self, *turns):
        self.turns = list(turns)
        self.requests = []
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **request):
        self.requests.append({**request, "messages": list(request["messages"])})
        return self.turns.pop(0)


def test_only_the_five_tools_are_offered():
    client = FakeClient(say("Nothing to report."))
    copilot.ask("Hello", SCENARIO, client)
    offered = client.requests[0]["tools"]
    assert [t["name"] for t in offered] == [
        "run_scenario", "get_ranked_assets", "get_facility_access", "run_optimiser",
        "explain_asset_bottleneck"]
    assert all(t["strict"] and t["input_schema"]["additionalProperties"] is False for t in offered)


def test_tool_call_returns_the_same_result_as_the_simulate_endpoint():
    dashboard = TestClient(app).post("/api/simulate", json=SCENARIO).json()
    client = FakeClient(turn(use("get_ranked_assets", {})),
                        say("The Head drain ranks first, with a service loss of 33."))
    reply = copilot.ask("Which assets are most vulnerable?", SCENARIO, client)

    assert reply["status"] == "ok"
    assert reply["run_id"] == dashboard["run_id"]
    assert reply["tool_calls"][0]["result"]["choke_points"] == dashboard["choke_points"][:8]
    sent = client.requests[1]["messages"][-1]["content"][0]
    assert sent["tool_use_id"] == "tu_1" and sent["is_error"] is False


@pytest.mark.parametrize("name", ["run_shell", "eval", "call", "_rerun", "__init__"])
def test_unknown_tools_are_rejected_and_not_run(name):
    client = FakeClient(turn(use(name, {"command": "rm -rf /"})), say("I cannot do that."))
    reply = copilot.ask("Do something", SCENARIO, client)
    call = reply["tool_calls"][0]
    assert call["is_error"] and "Unknown tool" in call["result"]["error"]
    assert client.requests[1]["messages"][-1]["content"][0]["is_error"] is True


@pytest.mark.parametrize("name, arguments", [
    ("run_scenario", {"rain_depth_mm": "lots"}),
    ("run_scenario", {"rain_depth_mm": -5}),
    ("run_scenario", {"area_id": "other"}),
    ("run_optimiser", {"budget_inr": -1}),
    ("explain_asset_bottleneck", {}),
])
def test_arguments_cannot_bypass_validation(name, arguments):
    result, failed = copilot.Tools(SCENARIO).call(name, arguments)
    assert failed and "error" in result


def test_what_if_and_budget_tools_run_the_model():
    tools = copilot.Tools(SCENARIO)
    changed, failed = tools.call("run_scenario", {"rain_depth_mm": 40})
    assert not failed
    assert changed["changed"]["run_id"] != changed["current"]["run_id"]
    assert changed["changed"]["inputs"]["rain_depth_mm"] == 40
    nothing, _ = tools.call("run_optimiser", {"budget_inr": 0})
    assert nothing["spent_inr"] == 0 and nothing["selected"] == []
    for name, arguments in [("get_facility_access", {}),
                            ("explain_asset_bottleneck", {"asset_id": "head drain"})]:
        result, failed = tools.call(name, arguments)
        assert not failed, result


def test_an_invented_number_withholds_the_answer():
    client = FakeClient(turn(use("get_ranked_assets", {})),
                        say("The flood will reach 4.7 metres and cost 987654 rupees."))
    reply = copilot.ask("How deep is the flood?", SCENARIO, client)
    assert reply["status"] == "ungrounded" and reply["answer"] is None
    assert reply["unverified_numbers"] == ["4.7", "987654"]
    assert reply["tool_calls"]


def test_identifiers_list_markers_and_rounding_are_not_invented():
    sources = [{"a": 533.3333, "b": 6000000.0, "delta": -8.0}]
    text = "1. UPG-004 at t2 cuts 8 points\n2. 533.3 m3 within 6,000,000 INR"
    assert copilot.unverified_numbers(text, sources) == []


def test_a_refusal_is_reported():
    reply = copilot.ask("?", SCENARIO, FakeClient(turn(stop="refusal")))
    assert reply["status"] == "refused" and reply["answer"] is None


def test_the_loop_is_bounded():
    client = FakeClient(*[turn(use("get_ranked_assets", {}))] * copilot.MAX_ROUNDS)
    assert copilot.ask("?", SCENARIO, client)["status"] == "error"
    assert len(client.requests) == copilot.MAX_ROUNDS


def test_without_a_key_the_copilot_is_unavailable_and_the_app_still_works(monkeypatch):
    monkeypatch.delenv(copilot.KEY_VARIABLE, raising=False)
    api = TestClient(app)
    assert api.get("/api/copilot/status").json()["available"] is False
    reply = api.post("/api/copilot", json={"question": "Hi", "scenario": SCENARIO})
    assert reply.status_code == 200
    assert reply.json()["status"] == "unavailable"
    assert "unavailable" in reply.json()["message"]
    assert api.post("/api/simulate", json=SCENARIO).status_code == 200


def test_a_failing_service_degrades_without_leaking_details():
    def broken(**_request):
        raise RuntimeError("secret internal detail")

    client = NS(beta=NS(messages=NS(create=broken)))
    reply = copilot.ask("Hi", SCENARIO, client)
    assert reply["status"] == "unavailable"
    assert "secret" not in str(reply["message"])


@pytest.mark.parametrize("body", [
    {"question": "", "scenario": SCENARIO},
    {"question": "x" * 501, "scenario": SCENARIO},
    {"question": "Hi"},
])
def test_bad_requests_are_rejected(body):
    assert TestClient(app).post("/api/copilot", json=body).status_code == 422


def test_replies_match_the_contract():
    path = Path(__file__).resolve().parents[2] / "contracts" / "copilot-response.schema.json"
    schema = json.loads(path.read_text(encoding="utf-8"))
    ok = FakeClient(turn(use("run_optimiser", {}), use("run_shell", {}, "tu_2")), say("Done."))
    for client in (ok, FakeClient(turn(stop="refusal"))):
        jsonschema.validate(copilot.ask("Hi", SCENARIO, client), schema)
