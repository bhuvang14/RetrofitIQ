"""POST /api/simulate service: run the engine and shape the contract response.

No hydrology here. States and volumes come from the engine's results.
"""

from __future__ import annotations

import hashlib
import json
import math

from . import corridor
from .engine import MODEL_VERSION, cascade_engine, config, hazard_model
from .optimiser import select_upgrades

STEP_LABELS = {
    "t0_baseline": "t0 · Before the storm",
    "t1_direct_stress": "t1 · Drains under load",
    "t2_cascade": "t2 · Roads and access",
    "t3_service_impact": "t3 · Services lost",
}

METRIC_LABELS = {
    "service_loss": ("Service loss", "priority points"),
    "lost_facility_count": ("Facilities lost", None),
    "blocked_road_count": ("Road segments blocked (proxy)", None),
    "overflow_volume_m3": ("Drain overflow", "m3"),
    "runoff_volume_m3": ("Runoff volume", "m3"),
}


def _finite(value: float):
    return round(value, 3) if math.isfinite(value) else None


def _frames(result) -> list:
    """Reshape the engine's step results into one full asset snapshot per step."""
    direct = result.steps["t1_direct_stress"]
    cascade = result.steps["t2_cascade"]
    impact = result.steps["t3_service_impact"]

    state = {asset[0]: {"state": "normal", "reasons": []} for asset in corridor.ASSETS}
    frames = []

    def snapshot(step):
        copy = {key: {**value, "reasons": list(value["reasons"])} for key, value in state.items()}
        frames.append({"step": step, "label": STEP_LABELS[step],
                       "provenance": "MODELLED_OUTPUT", "assets": copy})

    snapshot("t0_baseline")

    for name, drain_state in direct["drain_states"].items():
        overflow = direct["overflow_m3"].get(name, 0.0)
        state[name] = {
            "state": drain_state,
            "reasons": ["overflow"] if overflow > 0 else [],
            "overflow_m3": _finite(overflow),
            "utilisation": _finite(direct["drain_utilisation"][name]),
        }
    for name, power_state in direct["power_states"].items():
        state[name]["state"] = power_state
    snapshot("t1_direct_stress")

    for road in cascade["blocked_roads"]:
        state[road] = {"state": "blocked", "reasons": [f"overflow from {corridor.ROAD_DRAIN[road]}"]}
    for reason in ("unreachable", "unpowered", "over_capacity"):
        for name in cascade[f"{reason}_facilities"]:
            state[name]["state"] = "stressed"
            state[name]["reasons"].append(reason)
    snapshot("t2_cascade")

    for item in impact["lost_facilities"]:
        state[item["facility"]] = {"state": "lost", "reasons": item["reasons"]}
    snapshot("t3_service_impact")
    return frames


def _metrics(result) -> dict:
    return {
        "service_loss": result.service_loss,
        "lost_facility_count": len(result.lost_facilities),
        "blocked_road_count": len(result.blocked_roads),
        "overflow_volume_m3": round(sum(result.drain_overflow_m3.values()), 3),
        "runoff_volume_m3": round(result.steps["t1_direct_stress"]["runoff_volume_m3"], 3),
    }


def _digest(*parts) -> str:
    text = json.dumps(parts, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def run_simulation(request: dict) -> dict:
    """``request`` is an already validated simulate request."""
    rain = request["rainfall"]
    coefficient = rain.get("runoff_coefficient", config.DEFAULT_RUNOFF_COEFFICIENT)
    hazard = hazard_model.Hazard(
        rain_depth_mm=rain["rain_depth_mm"],
        duration_hours=rain["duration_hours"],
        runoff_coefficient=coefficient,
        catchment_area_ha=corridor.CATCHMENT_HA,
    )
    graph = corridor.build_graph()

    def evaluate(upgrades):
        return cascade_engine.evaluate(graph, hazard, upgrades=upgrades)

    def score(upgrades):
        metrics = _metrics(evaluate(upgrades))
        return (metrics["service_loss"], metrics["blocked_road_count"], metrics["overflow_volume_m3"])

    costs = {uid: cost for uid, _target, _label, cost in corridor.UPGRADES}
    budget = request["budget_inr"]
    selection = select_upgrades(costs, budget, score)
    spent = sum(costs[uid] for uid in selection.upgrade_ids)

    before, after = evaluate(set()), evaluate(selection.upgrade_ids)
    before_metrics, after_metrics = _metrics(before), _metrics(after)

    scenario = _digest(request, corridor.DATASET_VERSION)
    return {
        "schema_version": "1.0.0",
        "run_id": f"run_{_digest(scenario, MODEL_VERSION, selection.method)}",
        "scenario_id": f"scenario_{scenario}",
        "status": "COMPLETED",
        "model_version": MODEL_VERSION,
        "dataset_version": corridor.DATASET_VERSION,
        "request": request,
        "network": corridor.network_block(),
        "baseline": {"upgrade_ids": [], "frames": _frames(before)},
        "intervention": {
            "budget_inr": budget,
            "spent_inr": spent,
            "remaining_inr": budget - spent,
            "selection_method": selection.method,
            "options": [
                {"upgrade_id": uid, "target_asset_id": target, "label": label, "cost_inr": cost,
                 "cost_provenance": corridor.ASSUMED, "selected": uid in selection.upgrade_ids,
                 "reason": selection.reasons[uid]}
                for uid, target, label, cost in corridor.UPGRADES
            ],
        },
        "after": {"upgrade_ids": sorted(selection.upgrade_ids), "frames": _frames(after)},
        "comparison": [
            {"key": key, "label": label, "unit": unit, "baseline": before_metrics[key],
             "after": after_metrics[key], "delta": round(after_metrics[key] - before_metrics[key], 3),
             "provenance": "MODELLED_OUTPUT"}
            for key, (label, unit) in METRIC_LABELS.items()
        ],
        "assumptions": [
            "The corridor, its assets and their connections are synthetic, not surveyed Bengaluru data.",
            "Drain capacities, storage, catchment areas and priority weights are assumptions.",
            f"Runoff coefficient used: {coefficient:g}.",
            "A road is treated as blocked when its linked drain overflows by at least "
            f"{config.ROAD_OVERFLOW_THRESHOLD_M3:g} m3.",
            "An upgraded drain is treated as having unlimited capacity, which is optimistic.",
            "Upgrade costs are illustrative and have no source.",
        ],
        "warnings": [
            "Screening model only: not a calibrated flood prediction, flood depth or live warning.",
            "Road blocking is a modelled disruption proxy, not observed flooding.",
            "Upgrades are chosen by a placeholder search, not the adaptation optimiser.",
        ],
    }
