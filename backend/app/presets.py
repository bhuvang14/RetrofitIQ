"""Scenario presets and editable defaults, served to the UI from one place."""

from __future__ import annotations

from .engine import config

PRESETS = [
    {"preset": "heavy_rain", "label": "Heavy rain", "description": "Rainfall only.",
     "rain_depth_mm": 30, "duration_hours": 1,
     "temperature_c": None, "wind_speed_kmh": None, "aqi": None},
    {"preset": "storm", "label": "Storm (rain and wind)",
     "description": "Wind debris cuts drain capacity, so overflow rises.",
     "rain_depth_mm": 25, "duration_hours": 1,
     "temperature_c": None, "wind_speed_kmh": 80, "aqi": None},
    {"preset": "hot_still_day", "label": "Hot still day",
     "description": "Heat stress on power assets, with low wind and air quality as context.",
     "rain_depth_mm": 0, "duration_hours": 1,
     "temperature_c": 46, "wind_speed_kmh": 5, "aqi": 250},
]

DEFAULT_THRESHOLDS = {
    "road_overflow_m3": config.ROAD_OVERFLOW_THRESHOLD_M3,
    "heat_stress_c": config.HEAT_STRESS_TEMPERATURE_C,
    "heat_failure_c": config.HEAT_FAILURE_TEMPERATURE_C,
    "wind_gust_limit_kmh": config.WIND_GUST_LIMIT_KMH,
    "debris_capacity_reduction": config.WIND_DEBRIS_CAPACITY_REDUCTION,
}

THRESHOLD_UNITS = {
    "road_overflow_m3": "m3", "heat_stress_c": "degC", "heat_failure_c": "degC",
    "wind_gust_limit_kmh": "km/h", "debris_capacity_reduction": "fraction",
}

DEFAULT_REPAIR_HOURS = dict(config.REPAIR_HOURS)
