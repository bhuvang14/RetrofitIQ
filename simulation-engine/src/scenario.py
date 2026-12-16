"""One compound scenario: any mix of rainfall, heat, wind and air quality.

Rainfall and heat are handled by their own models.  This module adds the wind
threshold rule, the air-quality indicators, and hands every physical stress to
the single cascade in :mod:`src.cascade_engine`.

A hazard is inactive when its value is ``None`` (rain: zero depth).  Air quality
never changes a drain, road or substation state.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

from src import cascade_engine, config
from src.hazard_model import Hazard
from src.heat_model import Heat

__all__ = ["Scenario", "ScenarioResult", "WindEffects", "aqi_band", "air_quality_indicators",
           "wind_effects", "evaluate_scenario"]


def _finite(name: str, value: float, low: float = 0.0, high: float = math.inf) -> float:
    if not (math.isfinite(value) and low <= value <= high):
        raise ValueError(f"{name} must be between {low} and {high}, got {value!r}")
    return float(value)


@dataclass(frozen=True)
class Scenario:
    """Hazards and the editable thresholds that apply to them."""

    rain: Hazard
    heat: Optional[Heat] = None
    wind_gust_kmh: Optional[float] = None
    aqi: Optional[float] = None
    wind_gust_limit_kmh: float = config.WIND_GUST_LIMIT_KMH
    debris_capacity_reduction: float = config.WIND_DEBRIS_CAPACITY_REDUCTION
    road_overflow_threshold_m3: float = config.ROAD_OVERFLOW_THRESHOLD_M3

    def __post_init__(self) -> None:
        if self.wind_gust_kmh is not None:
            _finite("wind_gust_kmh", self.wind_gust_kmh)
        if self.aqi is not None:
            _finite("aqi", self.aqi, 0, 500)
        _finite("wind_gust_limit_kmh", self.wind_gust_limit_kmh)
        _finite("debris_capacity_reduction", self.debris_capacity_reduction, 0, 1)
        _finite("road_overflow_threshold_m3", self.road_overflow_threshold_m3)

    def active_hazards(self) -> List[str]:
        active = []
        if self.rain.rain_depth_mm > 0:
            active.append("rainfall")
        if self.heat is not None:
            active.append("heat")
        if self.wind_gust_kmh is not None:
            active.append("wind")
        if self.aqi is not None:
            active.append("air_quality")
        return active


@dataclass(frozen=True)
class WindEffects:
    """Exposed assets the gust reaches.  Empty when at or below the limit."""

    obstructed_roads: tuple = ()
    downed_power: tuple = ()
    debris_drains: tuple = ()


def wind_effects(graph: Any, gust_kmh: Optional[float], limit_kmh: float) -> WindEffects:
    """Threshold rule: a gust above the limit reaches every exposed asset."""
    if gust_kmh is None or gust_kmh <= limit_kmh:
        return WindEffects()

    def exposed(attribute: str, layer: str) -> tuple:
        return tuple(sorted(
            node for node, data in graph.nodes(data=True)
            if data.get(config.LAYER_ATTRIBUTE) == layer and data.get(attribute) is True
        ))

    return WindEffects(
        obstructed_roads=exposed(config.TREE_EXPOSED_ATTRIBUTE, config.LAYER_ROAD),
        downed_power=exposed(config.OVERHEAD_LINE_ATTRIBUTE, config.LAYER_POWER),
        debris_drains=exposed(config.DEBRIS_EXPOSED_ATTRIBUTE, config.LAYER_DRAINAGE),
    )


def aqi_band(aqi: float) -> str:
    """CPCB band of an index value; boundaries belong to the lower band."""
    value = round(_finite("aqi", aqi, 0, 500))  # the index is published in whole numbers
    return next(name for upper, name in config.AQI_BANDS if value <= upper)


def air_quality_indicators(graph: Any, aqi: Optional[float]) -> Optional[Dict[str, Any]]:
    """People and service-pressure indicators; ``None`` when air quality is inactive."""
    if aqi is None:
        return None
    band = aqi_band(aqi)
    return {
        "aqi": aqi,
        "band": band,
        "band_source": config.AQI_SOURCE,
        "clinic_demand_factor": config.AQI_CLINIC_DEMAND_FACTOR[band],
        "repair_time_factor": config.AQI_REPAIR_TIME_FACTOR[band],
        "clinics": sorted(
            node for node, data in graph.nodes(data=True) if data.get("service_type") == "clinic"
        ),
    }


@dataclass
class ScenarioResult:
    cascade: cascade_engine.CascadeResult
    wind: WindEffects = field(default_factory=WindEffects)
    air_quality: Optional[Dict[str, Any]] = None


def evaluate_scenario(graph: Any, scenario: Scenario,
                      upgrades: Optional[Iterable[str]] = None) -> ScenarioResult:
    """Run every active hazard through one cascade.  Never mutates its inputs."""
    wind = wind_effects(graph, scenario.wind_gust_kmh, scenario.wind_gust_limit_kmh)
    cascade = cascade_engine.evaluate(
        graph,
        scenario.rain,
        upgrades,
        heat=scenario.heat,
        failed_roads=wind.obstructed_roads,
        failed_power=wind.downed_power,
        drain_capacity_factors={
            name: 1.0 - scenario.debris_capacity_reduction for name in wind.debris_drains
        },
        road_overflow_threshold_m3=scenario.road_overflow_threshold_m3,
    )
    return ScenarioResult(cascade, wind, air_quality_indicators(graph, scenario.aqi))
