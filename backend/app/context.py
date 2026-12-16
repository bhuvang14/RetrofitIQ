"""Turn a validated request into the graph, hazards and plan scorer to run."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from .datasets import DATASETS, Dataset
from .engine import cascade_engine, config, hazard_model, heat_model, scenario
from .presets import DEFAULT_REPAIR_HOURS, DEFAULT_THRESHOLDS


@dataclass
class Context:
    dataset: Dataset
    graph: Any
    scenario: Any
    thresholds: dict
    repair_hours: dict
    coefficient: float
    rain_depth_mm: float
    #: upgrade names -> service loss, cached because optimisers revisit plans
    evaluator: Callable[[set], float]

    def run(self, upgrades):
        return scenario.evaluate_scenario(self.graph, self.scenario, upgrades)


def _given(block) -> dict:
    return {key: value for key, value in (block or {}).items() if value is not None}


def people_served(graph) -> dict:
    """Facility -> people assumed to rely on it; empty when the dataset gives none."""
    return {node: data["people_served"] for node, data in graph.nodes(data=True)
            if data.get("people_served")}


def _weight_by_people(graph) -> None:
    """Scale each priority weight by its people over the average facility's people.

    A facility relied on by twice the average counts twice; the unit stays
    priority points.
    """
    people = people_served(graph)
    if not people:
        return
    mean = sum(people.values()) / len(people)
    for node, count in people.items():
        graph.nodes[node]["priority_weight"] = round(
            cascade_engine.facility_priority(graph, node) * count / mean, 3)


def build_context(request: dict, effects: str = "base") -> Context:
    """``request`` is an already validated simulate request.

    ``effects`` picks the low, base or high assumption for nature-based measures.
    """
    dataset = DATASETS[request["area_id"]]
    graph = dataset.build_graph()
    if effects != "base":
        dataset.set_effects(graph, effects)
    rain = request["rainfall"]
    coefficient = rain.get("runoff_coefficient", config.DEFAULT_RUNOFF_COEFFICIENT)
    depth = rain["rain_depth_mm"]
    if request.get("climate_stress_test"):
        depth = round(depth * config.CLIMATE_STRESS_RAIN_FACTOR, 6)

    drainage = _given(request.get("drainage"))
    weights = request.get("facility_weights") or {}
    for _node, data in graph.nodes(data=True):
        if "capacity_m3s" in data:
            data["capacity_m3s"] *= drainage.get("capacity_factor", 1.0)
            data["storage_m3"] *= drainage.get("storage_factor", 1.0)
        if data.get("service_type") in weights:
            data["priority_weight"] = float(weights[data["service_type"]])
    if request.get("equity_weighting"):
        _weight_by_people(graph)

    thresholds = {**DEFAULT_THRESHOLDS, **_given(request.get("thresholds"))}
    temperature = request.get("temperature_c")
    compound = scenario.Scenario(
        rain=hazard_model.Hazard(
            rain_depth_mm=depth,
            duration_hours=rain["duration_hours"],
            runoff_coefficient=coefficient,
            catchment_area_ha=sum(data.get("area_ha", 0.0) for _n, data in graph.nodes(data=True)),
        ),
        heat=None if temperature is None else heat_model.Heat(
            temperature, thresholds["heat_stress_c"], thresholds["heat_failure_c"]),
        wind_gust_kmh=request.get("wind_speed_kmh"),
        aqi=request.get("aqi"),
        wind_gust_limit_kmh=thresholds["wind_gust_limit_kmh"],
        debris_capacity_reduction=thresholds["debris_capacity_reduction"],
        road_overflow_threshold_m3=thresholds["road_overflow_m3"],
    )

    cache: dict = {}

    def evaluator(upgrades: set) -> float:
        key = frozenset(upgrades)
        if key not in cache:
            cache[key] = scenario.evaluate_scenario(graph, compound, key).cascade.service_loss
        return cache[key]

    return Context(dataset, graph, compound, thresholds,
                   {**DEFAULT_REPAIR_HOURS, **_given(request.get("repair_hours"))},
                   coefficient, depth, evaluator)
