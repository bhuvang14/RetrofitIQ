"""RetrofitIQ API. Run from the repository root:

    python -m uvicorn app.main:app --app-dir backend --port 8000
"""

from __future__ import annotations

import logging
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .engine import MODEL_VERSION
from .models import SimulateRequest
from .simulate import run_simulation

app = FastAPI(title="RetrofitIQ")
log = logging.getLogger("retrofitiq")


def _error(status: int, code: str, message: str, field_errors=None) -> JSONResponse:
    body = {"error_code": code, "message": message, "request_id": str(uuid.uuid4())}
    if field_errors:
        body["field_errors"] = field_errors
    return JSONResponse(body, status_code=status)


@app.exception_handler(RequestValidationError)
async def invalid_request(_request: Request, exc: RequestValidationError):
    fields = {
        ".".join(str(part) for part in error["loc"][1:]) or "body": error["msg"]
        for error in exc.errors()
    }
    return _error(422, "INVALID_REQUEST", "The request is not valid.", fields)


@app.get("/health")
def health():
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.post("/api/simulate")
def simulate(body: SimulateRequest):
    try:
        return run_simulation(body.model_dump(exclude_none=True))
    except Exception:
        log.exception("simulation failed")  # details stay in the server log
        return _error(500, "SIMULATION_FAILED", "The simulation failed. Check the server log.")
