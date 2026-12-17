"""Mirrors contracts/simulate-request.schema.json (version 1.1)."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .datasets import DATASETS
from .engine import config

Preset = Literal["custom", "heavy_rain", "storm", "hot_still_day"]


class _Strict(BaseModel):
    # strict: "60" is not a number; NaN and infinity are rejected
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Rainfall(_Strict):
    rain_depth_mm: float = Field(ge=0, le=500)
    duration_hours: float = Field(gt=0, le=24)
    runoff_coefficient: Optional[float] = Field(default=None, ge=0, le=1)
    source_class: Literal["USER_ASSUMPTION"]


class Thresholds(_Strict):
    road_overflow_m3: Optional[float] = Field(default=None, ge=0, le=10000)
    heat_stress_c: Optional[float] = Field(default=None, ge=-10, le=80)
    heat_failure_c: Optional[float] = Field(default=None, ge=-10, le=80)
    wind_gust_limit_kmh: Optional[float] = Field(default=None, ge=0, le=250)
    debris_capacity_reduction: Optional[float] = Field(default=None, ge=0, le=1)


class Drainage(_Strict):
    capacity_factor: Optional[float] = Field(default=None, ge=0.1, le=3)
    storage_factor: Optional[float] = Field(default=None, ge=0, le=3)


class RepairHours(_Strict):
    drain: Optional[float] = Field(default=None, ge=0, le=720)
    road: Optional[float] = Field(default=None, ge=0, le=720)
    power: Optional[float] = Field(default=None, ge=0, le=720)


class SimulateRequest(_Strict):
    area_id: str
    rainfall: Rainfall
    budget_inr: float = Field(ge=0)
    #: omitted: chosen automatically within budget. Given (even empty): run exactly these.
    upgrade_ids: Optional[List[str]] = None
    # each hazard below is inactive when omitted or null
    temperature_c: Optional[float] = Field(default=None, ge=-10, le=60)
    wind_speed_kmh: Optional[float] = Field(default=None, ge=0, le=250)
    aqi: Optional[float] = Field(default=None, ge=0, le=500)
    preset: Optional[Preset] = None
    climate_stress_test: Optional[bool] = None
    #: weight each facility by the people assumed to rely on it
    equity_weighting: Optional[bool] = None
    thresholds: Optional[Thresholds] = None
    drainage: Optional[Drainage] = None
    repair_hours: Optional[RepairHours] = None
    #: priority weight per facility service type, e.g. {"clinic": 12}
    facility_weights: Optional[Dict[str, float]] = None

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

    @field_validator("facility_weights")
    @classmethod
    def bounded_weights(cls, value):
        if value and any(not 0 <= weight <= 100 for weight in value.values()):
            raise ValueError("weights must be between 0 and 100")
        return value

    @model_validator(mode="after")
    def heat_thresholds_in_order(self):
        given = self.thresholds
        if given is not None:
            stress = config.HEAT_STRESS_TEMPERATURE_C if given.heat_stress_c is None else given.heat_stress_c
            failure = config.HEAT_FAILURE_TEMPERATURE_C if given.heat_failure_c is None else given.heat_failure_c
            if stress >= failure:
                raise ValueError("heat_stress_c must be below heat_failure_c")
        return self


class CopilotRequest(_Strict):
    question: str = Field(min_length=1, max_length=500)
    #: the scenario the dashboard is showing
    scenario: SimulateRequest


class SpreadRequest(_Strict):
    """Mirrors contracts/area-spread-request.schema.json."""

    rain_depth_mm: float = Field(ge=0, le=500)
    duration_hours: float = Field(default=1.0, gt=0, le=24)
    road_overflow_m3: Optional[float] = Field(default=None, ge=0, le=100000)
    #: substations of the area that the scenario has already failed
    failed_power: List[str] = Field(default_factory=list, max_length=20)


class CitySimulateRequest(_Strict):
    """Mirrors contracts/city-simulate-request.schema.json."""

    catchment_id: str = Field(pattern=r"^c[0-9]{3}$")
    rain_depth_mm: float = Field(ge=0, le=500)
    duration_hours: float = Field(default=1.0, gt=0, le=24)
    runoff_coefficient: Optional[float] = Field(default=None, ge=0, le=1)
    #: simulate only this drain and what flows into it
    upstream_of: Optional[str] = Field(default=None, pattern=r"^dr_c[0-9]{3}_[0-9]{5}$")
