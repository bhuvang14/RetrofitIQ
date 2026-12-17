"""RetrofitIQ API. Run from the repository root:

    python -m uvicorn app.main:app --app-dir backend --port 8000
"""

from __future__ import annotations

import logging
import os
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

from . import city, copilot, guard, spread
from . import areas as areas_service
from .datasets import DATASETS
from .engine import MODEL_VERSION
from .models import CitySimulateRequest, CopilotRequest, SimulateRequest, SpreadRequest
from .presets import DEFAULT_REPAIR_HOURS, DEFAULT_THRESHOLDS, PRESETS
from .sensitivity import run_sensitivity
from .simulate import ScenarioError, run_simulation

app = FastAPI(title="RetrofitIQ")
log = logging.getLogger("retrofitiq")
# only needed when the site and the API are on different hosts; local dev uses the Vite proxy
app.add_middleware(CORSMiddleware, allow_origins=guard.allowed_origins(),
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type", guard.TOKEN_HEADER],
                   expose_headers=["Retry-After"])


def _error(status: int, code: str, message: str, field_errors=None, headers=None) -> JSONResponse:
    body = {"error_code": code, "message": message, "request_id": str(uuid.uuid4())}
    if field_errors:
        body["field_errors"] = field_errors
    return JSONResponse(body, status_code=status, headers=headers)


@app.exception_handler(RequestValidationError)
async def invalid_request(_request: Request, exc: RequestValidationError):
    fields = {
        ".".join(str(part) for part in error["loc"][1:]) or "body": error["msg"]
        for error in exc.errors()
    }
    return _error(422, "INVALID_REQUEST", "The request is not valid.", fields)


@app.exception_handler(HTTPException)
async def http_error(_request: Request, exc: HTTPException):
    """Unreadable bodies, unknown paths and wrong methods use the same error shape as the rest."""
    code = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}.get(exc.status_code, "INVALID_REQUEST")
    return _error(exc.status_code, code, str(exc.detail), headers=exc.headers)


@app.get("/health")
def health():
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.get("/api/v1/areas")
def areas():
    """Shape: contracts/areas-response.schema.json."""
    return {"areas": [_area_entry(d) for d in DATASETS.values() if d.listed], "presets": PRESETS,
            "defaults": {"thresholds": DEFAULT_THRESHOLDS, "repair_hours": DEFAULT_REPAIR_HOURS}}


def _area_entry(d):
    return {
        "area_id": d.area_id,
        "label": d.label,
        "description": d.description,
        "dataset_version": d.version,
        "provenance": d.provenance,
        "default_rain_depth_mm": d.default_rain_mm,
        "default_budget_inr": d.default_budget_inr,
        "upgrades": [
            {"upgrade_id": uid, "target_asset_id": target, "label": label,
             **d.option_fields(uid, target, cost)}
            for uid, target, label, cost in d.upgrades
        ],
    }


@app.get("/api/v1/areas/{area_id}")
def built_area(area_id: str):
    """One area, including one built from a drain. Shape: an item of the areas response."""
    try:
        return _area_entry(DATASETS[area_id])
    except KeyError as exc:
        return _error(404, "NOT_FOUND", str(exc.args[0]), {"area_id": str(exc.args[0])})


@app.get("/api/v1/areas/{area_id}/scene")
def area_scene(area_id: str):
    """Buildings, streets and drains for the 3D view. Shape: contracts/area-scene.schema.json."""
    try:
        return areas_service.scene(area_id)
    except KeyError as exc:
        return _error(404, "NOT_FOUND", str(exc.args[0]), {"area_id": str(exc.args[0])})


@app.post("/api/v1/areas/{area_id}/spread")
def area_spread(area_id: str, body: SpreadRequest):
    """What this area's water and power cuts do to the areas around it."""
    try:
        return spread.spread(area_id, body.model_dump(exclude_none=True))
    except KeyError as exc:
        return _error(404, "NOT_FOUND", str(exc.args[0]), {"area_id": str(exc.args[0])})
    except Exception:
        log.exception("spread run failed")
        return _error(500, "SIMULATION_FAILED", "The simulation failed. Check the server log.")


@app.post("/api/simulate")
def simulate(body: SimulateRequest):
    try:
        return run_simulation(body.model_dump(exclude_none=True))
    except ScenarioError as exc:
        return _error(422, "INVALID_REQUEST", "The request is not valid.", {exc.field: exc.message})
    except Exception:
        log.exception("simulation failed")  # details stay in the server log
        return _error(500, "SIMULATION_FAILED", "The simulation failed. Check the server log.")


@app.post("/api/sensitivity")
def sensitivity(body: SimulateRequest):
    """How much the recommendation depends on assumed thresholds and costs."""
    try:
        return run_sensitivity(body.model_dump(exclude_none=True))
    except Exception:
        log.exception("sensitivity run failed")
        return _error(500, "SIMULATION_FAILED", "The simulation failed. Check the server log.")


@app.get("/api/v1/city/catchments")
def city_catchments():
    """Shape: contracts/city-catchments-response.schema.json."""
    return city.catalogue()


@app.get("/api/v1/city/catchments/{catchment_id}/provenance")
def city_provenance(catchment_id: str):
    try:
        return city.ledger(catchment_id)
    except city.UnknownCatchment:
        return _error(404, "NOT_FOUND", "There is no such catchment.")


@app.post("/api/v1/city/simulate")
def city_simulate(body: CitySimulateRequest):
    try:
        return city.simulate(body.model_dump(exclude_none=True))
    except city.UnknownCatchment:
        return _error(404, "NOT_FOUND", "There is no such catchment or drain.")
    except Exception:
        log.exception("city simulation failed")
        return _error(500, "SIMULATION_FAILED", "The simulation failed. Check the server log.")


@app.get("/api/v1/city/runs/{run_id}")
def city_run(run_id: str):
    stored = city.load_run(run_id)
    return stored if stored else _error(404, "NOT_FOUND", "There is no stored run with that id.")


@app.get("/api/copilot/status")
def copilot_status():
    return copilot.status()


@app.post("/api/copilot")
def ask_copilot(body: CopilotRequest, request: Request):
    """An unavailable model service is a normal reply, not an HTTP error."""
    wait = guard.copilot_limit.retry_after(request.client.host if request.client else "unknown")
    if wait:  # before the token check, so guessing the token is limited too
        return _error(429, "RATE_LIMITED", f"Too many questions. Try again in {wait} seconds.",
                      headers={"Retry-After": str(wait)})
    if not guard.token_accepted(request.headers.get(guard.TOKEN_HEADER)):
        return _error(401, "DEMO_TOKEN_REQUIRED", "Enter the demo access code to use the assistant.")
    try:
        return copilot.ask(body.question, body.scenario.model_dump(exclude_none=True))
    except ScenarioError as exc:
        return _error(422, "INVALID_REQUEST", "The request is not valid.", {exc.field: exc.message})
    except Exception:
        log.exception("copilot scenario failed")
        return _error(500, "SIMULATION_FAILED", "The simulation failed. Check the server log.")

# One-host deployment: also serve the built site. Mounted last, so the API routes above win.
if os.environ.get("RETROFITIQ_SITE_DIR"):
    app.mount("/", StaticFiles(directory=os.environ["RETROFITIQ_SITE_DIR"], html=True), name="site")
