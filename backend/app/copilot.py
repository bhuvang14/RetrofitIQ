"""POST /api/copilot: a language model that may only call five read-only tools.

Every tool is a thin view of ``run_simulation``, so the copilot reads the same
scenario result as the dashboard and the report. Nothing the model writes is
executed, and an answer quoting a number that no tool returned is withheld.
"""

from __future__ import annotations

import json
import logging
import os
import re

from pydantic import ValidationError

from .guard import demo_token, positive_int
from .models import SimulateRequest
from .simulate import ScenarioError, run_simulation

log = logging.getLogger("retrofitiq")

KEY_VARIABLE = "ANTHROPIC_API_KEY"
MODEL_VARIABLE = "RETROFITIQ_COPILOT_MODEL"
DEFAULT_MODEL = "claude-opus-5-5"
MAX_ROUNDS = 6
#: output-token caps: per model call, and across all the calls made for one question
TOKENS_VARIABLE = "RETROFITIQ_COPILOT_MAX_TOKENS"
DEFAULT_MAX_TOKENS = 4000
QUESTION_BUDGET = 3  # times the per-call cap

SYSTEM = (
    "You explain results from RetrofitIQ, a screening-level prototype whose corridor data "
    "is synthetic or has assumed engineering values. It is not a forecast or a warning system.\n"
    "Get every fact from the tools. Quote numbers exactly as the tools return them: do not add, "
    "subtract, convert, round, abbreviate or estimate. If the tools cannot answer, say so.\n"
    "Describe results as modelled. Name assets by their label. Answer in plain text, under "
    "150 words."
)


class CopilotUnavailable(Exception):
    pass


def _schema(properties: dict, required=()) -> dict:
    return {"type": "object", "properties": properties, "required": list(required),
            "additionalProperties": False}


def _tool(name: str, description: str, properties: dict, required=()) -> dict:
    return {"name": name, "description": description, "strict": True,
            "input_schema": _schema(properties, required)}


NUMBER = {"type": "number"}

TOOLS = [
    _tool("run_scenario",
          "Run the current scenario with some inputs changed. Call it for what-if questions such "
          "as more rain. With no arguments it returns the current scenario.",
          {"rain_depth_mm": NUMBER, "duration_hours": NUMBER, "temperature_c": NUMBER,
           "wind_speed_kmh": NUMBER, "climate_stress_test": {"type": "boolean"}}),
    _tool("get_ranked_assets",
          "Assets ranked by the service lost when each one alone fails, plus drain overflow. Call "
          "it for the most vulnerable or most critical assets.", {}),
    _tool("get_facility_access",
          "Road access, power and capacity for every critical facility, before and after the "
          "selected upgrades.", {}),
    _tool("run_optimiser",
          "Compare upgrade strategies within a budget in INR. Call it for the best intervention. "
          "Without budget_inr it uses the current budget.", {"budget_inr": NUMBER}),
    _tool("explain_asset_bottleneck",
          "Why one asset matters: its rank, what it depends on, what depends on it and its modelled "
          "state.", {"asset_id": {"type": "string"}}, ["asset_id"]),
]


def _summary(result) -> dict:
    return {
        "run_id": result["run_id"],
        "inputs": {item["name"]: item["value"] for item in result["inputs"]
                   if item["value"] is not None},
        "comparison": result["comparison"],
        "selected_upgrades": [o["label"] for o in result["intervention"]["options"] if o["selected"]],
        "lost_facilities_before": _lost(result, "baseline"),
        "lost_facilities_after": _lost(result, "after"),
    }


def _lost(result, side) -> list:
    return [f["label"] for f in result["accessibility"][side]["facilities"] if f["lost"]]


def _validated(request: dict) -> dict:
    """Normalised exactly as the HTTP endpoint does, so run ids match the dashboard's."""
    return SimulateRequest.model_validate(request).model_dump(exclude_none=True)


class Tools:
    """The allow-list. ``scenario`` is a validated simulate request."""

    def __init__(self, scenario: dict):
        self.scenario = _validated(scenario)
        self.base = run_simulation(self.scenario)

    def _rerun(self, request: dict) -> dict:
        return run_simulation(_validated(request))

    def run_scenario(self, rain_depth_mm=None, duration_hours=None, temperature_c=None,
                     wind_speed_kmh=None, climate_stress_test=None):
        rain = {"rain_depth_mm": rain_depth_mm, "duration_hours": duration_hours}
        rain = {k: v for k, v in rain.items() if v is not None}
        other = {"temperature_c": temperature_c, "wind_speed_kmh": wind_speed_kmh,
                 "climate_stress_test": climate_stress_test}
        other = {k: v for k, v in other.items() if v is not None}
        if not rain and not other:
            return {"current": _summary(self.base)}
        request = {**self.scenario, **other, "rainfall": {**self.scenario["rainfall"], **rain}}
        return {"current": _summary(self.base), "changed": _summary(self._rerun(request))}

    def get_ranked_assets(self):
        return {"run_id": self.base["run_id"], "choke_points": self.base["choke_points"][:8],
                "drainage_before_upgrades": self.base["drainage"]["baseline"]}

    def get_facility_access(self):
        return {"run_id": self.base["run_id"], "before": self.base["accessibility"]["baseline"],
                "after": self.base["accessibility"]["after"]}

    def run_optimiser(self, budget_inr=None):
        result = self.base
        if budget_inr is not None:
            request = {**self.scenario, "budget_inr": budget_inr}
            request.pop("upgrade_ids", None)
            result = self._rerun(request)
        labels = {o["upgrade_id"]: o["label"] for o in result["intervention"]["options"]}
        return {
            "run_id": result["run_id"],
            "budget_inr": result["intervention"]["budget_inr"],
            "spent_inr": result["intervention"]["spent_inr"],
            "selected": [o for o in result["intervention"]["options"] if o["selected"]],
            "strategies": [{**s, "upgrades": [labels[u] for u in s["upgrade_ids"]]}
                           for s in result["strategies"]],
            "comparison": result["comparison"],
            "cost_scenarios": result["intervention"]["cost_scenarios"],
            "effect_scenarios": result["intervention"]["effect_scenarios"],
            "portfolios": result["intervention"]["portfolios"],
            "ranking": result["intervention"]["ranking"],
            "equity": result["equity"],
            "cost_note": "Costs are screening estimates, not quotes. Each option's cost_basis "
                         "says where its figure comes from.",
        }

    def explain_asset_bottleneck(self, asset_id):
        assets = {a["asset_id"]: a for a in self.base["network"]["assets"]}
        if asset_id not in assets:
            matches = [k for k, a in assets.items() if a["label"].lower() == asset_id.lower()]
            if not matches:
                return {"error": "Unknown asset.",
                        "known_assets": {k: a["label"] for k, a in assets.items()}}
            asset_id = matches[0]
        rank = next((i for i, c in enumerate(self.base["choke_points"], 1)
                     if c["asset_id"] == asset_id), None)
        links = self.base["dependencies"]
        return {
            "run_id": self.base["run_id"],
            "asset_id": asset_id,
            "label": assets[asset_id]["label"],
            "rank": rank,
            "service_loss_if_it_alone_fails": next(
                (c["score"] for c in self.base["choke_points"] if c["asset_id"] == asset_id), None),
            "depends_on": [d for d in links if d["destination"] == asset_id],
            "depended_on_by": [d for d in links if d["source"] == asset_id],
            "modelled_state_before_upgrades":
                self.base["baseline"]["frames"][-1]["assets"][asset_id],
            "asset_labels": {k: a["label"] for k, a in assets.items()},
        }

    def call(self, name: str, arguments) -> tuple:
        """Run one allow-listed tool. Returns ``(result, is_error)``."""
        spec = next((t for t in TOOLS if t["name"] == name), None)
        if spec is None:
            return {"error": f"Unknown tool: {name}. It was not run."}, True
        allowed = spec["input_schema"]
        if (not isinstance(arguments, dict) or set(arguments) - set(allowed["properties"])
                or set(allowed["required"]) - set(arguments)
                or any(not _matches(value, allowed["properties"][key]["type"])
                       for key, value in arguments.items())):
            return {"error": "Invalid arguments. The tool was not run."}, True
        try:
            result = getattr(self, name)(**arguments)
        except ScenarioError as exc:
            return {"error": exc.message}, True
        except ValidationError as exc:
            return {"error": "; ".join(e["msg"] for e in exc.errors())}, True
        return result, "error" in result


def _matches(value, kind: str) -> bool:
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, {"string": str, "boolean": bool}[kind])


_IDENTIFIER = re.compile(r"\b[A-Za-z]+(?:[-_][A-Za-z]+)*[-_]?\d+\b")
_LIST_MARKER = re.compile(r"(?m)^\s*\d+[.)]\s")
_FIGURE = re.compile(r"\d+(?:,\d+)*(?:\.\d+)?")


def _figures(text: str) -> list:
    return _FIGURE.findall(_LIST_MARKER.sub(" ", _IDENTIFIER.sub(" ", text)))


def unverified_numbers(answer: str, sources: list) -> list:
    """Figures in ``answer`` that appear nowhere in the sources (rounding allowed).

    Numbers written as words are not checked.
    """
    known = [float(f.replace(",", "")) for source in sources
             for f in _FIGURE.findall(json.dumps(source))]
    missing = []
    for figure in _figures(answer):
        plain = figure.replace(",", "")
        places = len(plain.partition(".")[2])
        if not any(round(value, places) == float(plain) for value in known):
            missing.append(figure)
    return missing


def make_client():
    """The real client, or ``CopilotUnavailable`` when it cannot be used."""
    key = os.environ.get(KEY_VARIABLE, "").strip()
    if not key:
        raise CopilotUnavailable(
            f"{KEY_VARIABLE} is not set on the server, so the assistant is switched off.")
    try:
        import anthropic
    except ImportError:
        raise CopilotUnavailable("The anthropic package is not installed on the server.")
    return anthropic.Anthropic(api_key=key, timeout=60.0, max_retries=1)


def status() -> dict:
    needed = bool(demo_token())
    try:
        make_client()
    except CopilotUnavailable as exc:
        return {"available": False, "message": str(exc), "token_required": needed}
    return {"available": True, "message": "The copilot is configured.", "token_required": needed}


def _reply(tools, state, message=None, answer=None, calls=(), unverified=()) -> dict:
    return {"status": state, "answer": answer, "message": message, "tool_calls": list(calls),
            "unverified_numbers": list(unverified), "run_id": tools.base["run_id"],
            "scenario_id": tools.base["scenario_id"], "limitations": tools.base["limitations"]}


def ask(question: str, scenario: dict, client=None) -> dict:
    """``scenario`` is a simulate request."""
    tools = Tools(scenario)
    try:
        client = client or make_client()
        return _converse(question, tools, client)
    except CopilotUnavailable as exc:
        return _reply(tools, "unavailable", f"Copilot unavailable: {exc}")
    except Exception:
        log.exception("copilot request failed")  # details stay in the server log
        return _reply(tools, "unavailable",
                      "Copilot unavailable: the language model service could not be reached.")


def _converse(question: str, tools: Tools, client) -> dict:
    model = os.environ.get(MODEL_VARIABLE) or DEFAULT_MODEL
    messages = [{"role": "user", "content": question}]
    calls: list = []
    per_call = positive_int(TOKENS_VARIABLE, DEFAULT_MAX_TOKENS)
    remaining = per_call * QUESTION_BUDGET

    for _round in range(MAX_ROUNDS):
        if remaining <= 0:
            break
        response = client.beta.messages.create(
            model=model,
            max_tokens=min(per_call, remaining),
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
            output_config={"effort": "medium"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        usage = getattr(response, "usage", None)
        remaining -= getattr(usage, "output_tokens", 0) or 0
        if response.stop_reason == "refusal":
            return _reply(tools, "refused", "The model declined to answer this question.",
                          calls=calls)
        if response.stop_reason == "max_tokens":
            break
        uses = [b for b in response.content if b.type == "tool_use"]
        if not uses:
            answer = "".join(b.text for b in response.content if b.type == "text").strip()
            if not answer:
                break
            sources = [question, SYSTEM, [c["result"] for c in calls]]
            missing = unverified_numbers(answer, sources)
            if missing:
                return _reply(tools, "ungrounded",
                              "The answer was withheld because it quoted numbers that no tool "
                              "returned. The tool results below are unaffected.",
                              calls=calls, unverified=missing)
            return _reply(tools, "ok", answer=answer, calls=calls)

        messages.append({"role": "assistant", "content": response.content})
        results = []
        for use in uses:
            result, failed = tools.call(use.name, use.input)
            calls.append({"tool": use.name, "arguments": use.input, "result": result,
                          "is_error": failed})
            results.append({"type": "tool_result", "tool_use_id": use.id,
                            "content": json.dumps(result), "is_error": failed})
        messages.append({"role": "user", "content": results})

    return _reply(tools, "error", "The copilot could not finish an answer.", calls=calls)
