"""Mirrors contracts/simulate-request.schema.json."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from .corridor import AREA_ID


class _Strict(BaseModel):
    # strict: "60" is not a number; NaN and infinity are rejected
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Rainfall(_Strict):
    rain_depth_mm: float = Field(ge=0, le=500)
    duration_hours: float = Field(gt=0, le=24)
    runoff_coefficient: Optional[float] = Field(default=None, ge=0, le=1)
    source_class: Literal["USER_ASSUMPTION"]


class SimulateRequest(_Strict):
    area_id: Literal[AREA_ID]
    rainfall: Rainfall
    budget_inr: float = Field(ge=0)
