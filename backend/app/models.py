"""Mirrors contracts/simulate-request.schema.json."""

from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .datasets import DATASETS


class _Strict(BaseModel):
    # strict: "60" is not a number; NaN and infinity are rejected
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Rainfall(_Strict):
    rain_depth_mm: float = Field(ge=0, le=500)
    duration_hours: float = Field(gt=0, le=24)
    runoff_coefficient: Optional[float] = Field(default=None, ge=0, le=1)
    source_class: Literal["USER_ASSUMPTION"]


class SimulateRequest(_Strict):
    area_id: str
    rainfall: Rainfall
    budget_inr: float = Field(ge=0)
    #: omitted: chosen automatically within budget. Given (even empty): run exactly these.
    upgrade_ids: Optional[List[str]] = None

    @field_validator("area_id")
    @classmethod
    def known_area(cls, value: str) -> str:
        if value not in DATASETS:
            raise ValueError(f"unknown dataset; choose one of {', '.join(DATASETS)}")
        return value

    @field_validator("upgrade_ids")
    @classmethod
    def no_duplicates(cls, value):
        if value is not None and len(value) != len(set(value)):
            raise ValueError("must not repeat an upgrade")
        return value
