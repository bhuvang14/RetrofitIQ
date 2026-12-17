"""POST /api/simulate service: run the engine and shape the contract response.

No hydrology here. States and volumes come from the engine's results. The one
response built here is the canonical scenario result: the dashboard, the report
and the copilot all read it.
"""

from __future__ import annotations

import hashlib
import json

from . import provenance, report
from .context import build_context, people_served
from .datasets import ASSUMED
from .engine import MODEL_VERSION, cascade_engine, config
from .optimiser import Selection, select_upgrades
from .presets import THRESHOLD_UNITS
from .report import finite

SCHEMA_VERSION = "1.6.0"

STEP_LABELS = {
    "t0_baseline": "t0 · Baseline",
    "t1_direct_stress": "t1 · Direct stress",
    "t2_cascade": "t2 · Cascade",
    "t3_service_impact": "t3 · Service impact",
}

METRIC_LABELS = {
    "service_loss": ("Service loss", "priority points"),
    "lost_facility_count": ("Facilities lost", None),
    "blocked_road_count": ("Road segments blocked (proxy)", None),
    "overflow_volume_m3": ("Drain overflow", "m3"),
    "runoff_volume_m3": ("Runoff volume", "m3"),
    "repair_crew_hours": ("Assumed repair effort", "crew-hours"),
    "people_affected": ("People relying on lost facilities (assumed)", "people"),
}

LIMITATIONS = [
    "The corridor data is synthetic; only the road name is real.",
    "Capacities and drainage directions are assumed, not surveyed.",
    "Costs in INR are illustrative and unverified.",
    "Road blocking uses a proxy rule, not flood depth or extent.",
    "The power layout is synthetic.",
    "The model has not been validated against observations.",
    "Outputs are not calibrated flood depths, surveyed municipal data, verified costs or live warnings.",
]


class ScenarioError(ValueError):
    """A request that is well formed but cannot be run on this dataset."""

    def __init__(self, field: str, message: str):
        super().__init__(message)
        self.field = field
        self.message = message


def _frames(result, asset_ids, road_drains, label_of) -> list:
    """Reshape the engine's step results into one full asset snapshot per step."""
    modelled, wind = result.cascade, result.wind
    direct = modelled.steps["t1_direct_stress"]
    cascade = modelled.steps["t2_cascade"]
    impact = modelled.steps["t3_service_impact"]

    state = {asset_id: {"state": "normal", "reasons": []} for asset_id in asset_ids}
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
            "overflow_m3": finite(overflow),
            "utilisation": finite(direct["drain_utilisation"][name]),
        }
    for name in direct["stopped_pumps"]:
        state[name]["reasons"].append("pump stopped (no power)")
    for name in wind.debris_drains:
        state[name]["reasons"].append("debris (wind)")
    for name, power_state in direct["power_states"].items():
        state[name]["state"] = power_state
    for name, heat_state in direct["heat_states"].items():
        if heat_state != "normal":
            state[name]["reasons"].append("heat")
            if state[name]["state"] == "normal":
                state[name]["state"] = heat_state
    for name in wind.downed_power:
        if state[name]["state"] == "failed":
            state[name]["reasons"].append("overhead line down (wind)")
    snapshot("t1_direct_stress")

    for road in cascade["blocked_roads"]:
        reasons = ["fallen tree (wind)"] if road in wind.obstructed_roads else []
        if modelled.drain_overflow_m3.get(road_drains.get(road)):
            reasons.append(f"overflow from {label_of(road_drains[road])}")
        state[road] = {"state": "blocked", "reasons": reasons}
    for reason in ("unreachable", "unpowered", "over_capacity"):
        for name in cascade[f"{reason}_facilities"]:
            state[name]["state"] = "stressed"
            state[name]["reasons"].append(reason)
    snapshot("t2_cascade")

    for item in impact["lost_facilities"]:
        state[item["facility"]] = {"state": "lost", "reasons": item["reasons"]}
    snapshot("t3_service_impact")
    return frames


def _metrics(result, recovered, people) -> dict:
    cascade = result.cascade
    return {
        "service_loss": cascade.service_loss,
        "lost_facility_count": len(cascade.lost_facilities),
        "blocked_road_count": len(cascade.blocked_roads),
        "overflow_volume_m3": round(sum(cascade.drain_overflow_m3.values()), 3),
        "runoff_volume_m3": round(cascade.steps["t1_direct_stress"]["runoff_volume_m3"], 3),
        "repair_crew_hours": recovered["crew_hours"],
        "people_affected": sum(people.get(name, 0) for name in cascade.lost_facilities),
    }


def _digest(*parts) -> str:
    text = json.dumps(parts, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def _inputs(request, context) -> list:
    """Every scenario input with its unit and provenance. ``None`` means inactive."""
    rain = request["rainfall"]

    def item(name, value, unit):
        return {"name": name, "value": value, "unit": unit, "provenance": ASSUMED}

    found = [
        item("rain_depth_mm", rain["rain_depth_mm"], "mm"),
        item("rain_depth_modelled_mm", context.rain_depth_mm, "mm"),
        item("duration_hours", rain["duration_hours"], "h"),
        item("rain_intensity_mm_h", round(context.rain_depth_mm / rain["duration_hours"], 3), "mm/h"),
        item("runoff_coefficient", context.coefficient, "fraction"),
        item("temperature_c", request.get("temperature_c"), "degC"),
        item("wind_speed_kmh", request.get("wind_speed_kmh"), "km/h"),
        item("aqi", request.get("aqi"), "index 0-500"),
        item("climate_stress_test", bool(request.get("climate_stress_test")), None),
        item("equity_weighting", bool(request.get("equity_weighting")), None),
        item("budget_inr", request["budget_inr"], "INR"),
    ]
    found += [item(key, value, THRESHOLD_UNITS[key]) for key, value in context.thresholds.items()]
    found += [item(f"repair_hours_{key}", value, "h") for key, value in context.repair_hours.items()]
    return found


def _assumptions(request, context) -> list:
    found = [
        context.dataset.notes.get(
            "network", "The network, its assets and their connections are synthetic, not surveyed "
                       "Bengaluru data."),
        "Drain capacities, storage, catchment areas and priority weights are assumptions.",
        f"Runoff coefficient used: {context.coefficient:g}.",
        "A road is treated as blocked when its linked drain overflows by at least "
        f"{context.thresholds['road_overflow_m3']:g} m3.",
        "An upgraded drain is treated as having unlimited capacity, which is optimistic.",
        context.dataset.notes.get("costs", "Upgrade costs are illustrative and have no source."),
        "Automatic selection minimises service loss, then cost."
        + ("" if len(context.dataset.upgrades) <= config.MAX_EXACT_UPGRADES else
           " There are too many upgrades to try every plan, so a greedy benefit-per-rupee search is "
           "used and the plan may not be the best one."),
        "Repair times are assumed, and crew availability is not modelled.",
    ]
    if request.get("equity_weighting"):
        found.append("Equity weighting is on: each priority weight is scaled by the assumed number "
                     "of people relying on that facility. These are not enrolment, patient or census figures.")
    if context.dataset.nature:
        found.append(context.dataset.notes["nature"])
    if request.get("temperature_c") is not None:
        found.append("Heat derates heat-sensitive substations between the assumed stress and "
                     "failure temperatures.")
    if request.get("wind_speed_kmh") is not None:
        found.append("Wind is a threshold rule on assumed exposed trees, overhead lines and drains; "
                     "there are no failure probabilities.")
    if request.get("aqi") is not None:
        found.append(f"Air quality bands: {config.AQI_SOURCE}. It affects demand and repair-time "
                     "indicators only, never the physical network.")
    if request.get("climate_stress_test"):
        found.append(f"Stress test: rainfall multiplied by {config.CLIMATE_STRESS_RAIN_FACTOR:g}. "
                     "This is a what-if, not a climate projection.")
    return found


def _select(context, request) -> Selection:
    """The plan to run, plus the three strategies for comparison."""
    dataset = context.dataset
    costs = {uid: cost for uid, _target, _label, cost in dataset.upgrades}
    budget = request["budget_inr"]
    chosen = request.get("upgrade_ids")
    if chosen is not None:
        unknown = sorted(set(chosen) - set(costs))
        if unknown:
            raise ScenarioError("upgrade_ids", f"Unknown upgrade for this dataset: {', '.join(unknown)}")
        total = sum(costs[uid] for uid in chosen)
        if total > budget:
            raise ScenarioError("upgrade_ids", f"Selected upgrades cost {total}, more than the budget.")

    selection = select_upgrades(context.graph, context.scenario.rain, dataset.upgrades, budget,
                                context.evaluator)
    if chosen is None:
        return selection
    reasons = {uid: "Chosen by you" if uid in chosen else "Not chosen" for uid in costs}
    return Selection(set(chosen), "USER_SELECTED", reasons, selection.strategies,
                     selection.optimiser_method)


def _cost_scenarios(context, budget, base_plan) -> list:
    """The optimiser's plan if every upgrade cost its low, or its high, estimate."""
    dataset = context.dataset
    found = []
    for key, label in (("low", "Low cost estimates"), ("high", "High cost estimates")):
        options = tuple(
            (uid, target, name, dataset.cost_fields(uid, cost)[f"cost_{key}_inr"])
            for uid, target, name, cost in dataset.upgrades)
        plan = select_upgrades(context.graph, context.scenario.rain, options, budget,
                               context.evaluator).upgrade_ids
        found.append({
            "key": key,
            "label": label,
            "upgrade_ids": sorted(plan),
            "spent_inr": sum(cost for uid, _target, _name, cost in options if uid in plan),
            "service_loss_after": context.evaluator(plan),
            "plan_changed": plan != base_plan,
        })
    return found


def _effect_scenarios(request, context, budget, base_plan) -> list:
    """The optimiser's plan if nature-based measures work less, or more, than assumed."""
    dataset = context.dataset
    if not dataset.nature:
        return []
    costs = {uid: cost for uid, _target, _name, cost in dataset.upgrades}
    found = []
    for key, label in (("low", "Weaker nature-based effects"), ("high", "Stronger nature-based effects")):
        variant = build_context(request, effects=key)
        plan = select_upgrades(variant.graph, variant.scenario.rain, dataset.upgrades, budget,
                               variant.evaluator).upgrade_ids
        found.append({
            "key": key,
            "label": label,
            "upgrade_ids": sorted(plan),
            "spent_inr": sum(costs[uid] for uid in plan),
            "service_loss_after": variant.evaluator(plan),
            "plan_changed": plan != base_plan,
        })
    return found


PORTFOLIOS = (
    ("grey_only", "Grey only", ("grey",)),
    ("nature_only", "Nature-based only", ("nature_based",)),
    ("mixed", "Mixed", ("grey", "nature_based")),
)


def _portfolios(context, budget) -> list:
    """The optimiser's best plan when it may use only some kinds of measure."""
    dataset = context.dataset
    baseline = context.evaluator(set())
    found = []
    for key, label, allowed in PORTFOLIOS:
        options = tuple(
            option for option in dataset.upgrades
            if ("nature_based" if option[0] in dataset.nature else "grey") in allowed)
        plan = select_upgrades(context.graph, context.scenario.rain, options, budget,
                               context.evaluator).upgrade_ids
        cost = sum(option[3] for option in options if option[0] in plan)
        loss = context.evaluator(plan)
        found.append({
            "key": key,
            "label": label,
            "available": bool(options),
            "upgrade_ids": sorted(plan),
            "cost_inr": cost,
            "service_loss_after": loss,
            "benefit": baseline - loss,
            "benefit_per_lakh_inr": round((baseline - loss) / cost * 100_000, 4) if cost else 0,
            "overflow_volume_m3": round(sum(context.run(plan).cascade.drain_overflow_m3.values()), 3),
        })
    return found


def _ranking(context, other) -> list:
    """Each upgrade on its own, best value first, with its place under the other weighting."""
    dataset = context.dataset

    def overflow(plan):
        return sum(context.run(plan).cascade.drain_overflow_m3.values())

    water = overflow(set())
    reduced = {uid: water - overflow({uid}) for uid, _target, _name, _cost in dataset.upgrades}

    def rank(scored):
        rows = []
        baseline = scored.evaluator(set())
        for uid, _target, _name, cost in dataset.upgrades:
            benefit = baseline - scored.evaluator({uid})
            rows.append((uid, benefit, benefit / cost * 100_000 if cost else 0.0, cost))
        # ties in service terms are settled by water kept off the street per rupee
        rows.sort(key=lambda r: (-r[2], -reduced[r[0]] / r[3] if r[3] else 0.0, r[3], r[0]))
        return rows

    other_place = {row[0]: place for place, row in enumerate(rank(other), 1)}
    return [
        {"upgrade_id": uid, "rank": place, "rank_other_weighting": other_place[uid],
         "benefit": round(benefit, 3), "benefit_per_lakh_inr": round(per_lakh, 4),
         "overflow_reduced_m3": round(reduced[uid], 3)}
        for place, (uid, benefit, per_lakh, _cost) in enumerate(rank(context), 1)
    ]


def _equity(request, context, other, budget, base_plan) -> dict:
    """Who is assumed to rely on each facility, and whether weighting them changes the plan."""
    graph = context.graph
    people = people_served(graph)
    enabled = bool(request.get("equity_weighting"))
    other_plan = select_upgrades(other.graph, other.scenario.rain, context.dataset.upgrades, budget,
                                 other.evaluator).upgrade_ids
    weighted, plain = (graph, other.graph) if enabled else (other.graph, graph)
    return {
        "available": bool(people),
        "enabled": enabled,
        "facilities": [
            {"asset_id": node, "label": context.dataset.label_of(node), "people_served": count,
             "people_low": graph.nodes[node].get("people_served_low", count),
             "people_high": graph.nodes[node].get("people_served_high", count),
             "weight": cascade_engine.facility_priority(plain, node),
             "equity_weight": cascade_engine.facility_priority(weighted, node),
             "provenance": ASSUMED}
            for node, count in sorted(people.items())
        ],
        "plan_other_weighting": sorted(other_plan),
        "plan_changed": other_plan != base_plan,
    }


def run_simulation(request: dict) -> dict:
    """``request`` is an already validated simulate request."""
    context = build_context(request)
    dataset = context.dataset
    network = report.network_of(context)

    costs = {uid: cost for uid, _target, _label, cost in dataset.upgrades}
    budget = request["budget_inr"]
    selection = _select(context, request)
    selected = selection.upgrade_ids
    spent = sum(costs[uid] for uid in selected)

    runs = {"baseline": context.run(set()), "after": context.run(selected)}
    recovered = {side: report.recovery(context, run) for side, run in runs.items()}
    people = people_served(context.graph)
    metrics = {side: _metrics(run, recovered[side], people) for side, run in runs.items()}
    other = build_context({**request, "equity_weighting": not request.get("equity_weighting")})
    asset_ids = list(dataset.layout)
    frames = {side: _frames(run, asset_ids, network.road_drain_links, dataset.label_of)
              for side, run in runs.items()}
    links = report.dependencies(context, network)

    def affected(side):
        return [{"asset_id": asset_id, "state": entry["state"], "reasons": entry["reasons"]}
                for asset_id, entry in frames[side][-1]["assets"].items()
                if entry["state"] != "normal" or entry["reasons"]]

    scenario_hash = _digest(request, dataset.version)
    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": f"run_{_digest(scenario_hash, MODEL_VERSION, selection.method)}",
        "scenario_id": f"scenario_{scenario_hash}",
        "status": "COMPLETED",
        "model_version": MODEL_VERSION,
        "dataset_version": dataset.version,
        "request": request,
        "preset": request.get("preset", "custom"),
        "active_hazards": context.scenario.active_hazards(),
        "inputs": _inputs(request, context),
        "network": dataset.network_block(),
        "baseline": {"upgrade_ids": [], "frames": frames["baseline"]},
        "intervention": {
            "budget_inr": budget,
            "spent_inr": spent,
            "remaining_inr": budget - spent,
            "selection_method": selection.method,
            "optimiser_method": selection.optimiser_method,
            "options": [
                {"upgrade_id": uid, "target_asset_id": target, "label": label,
                 **dataset.option_fields(uid, target, cost),
                 "selected": uid in selected, "reason": selection.reasons[uid]}
                for uid, target, label, cost in dataset.upgrades
            ],
            "cost_scenarios": _cost_scenarios(context, budget, set(selection.strategies[0]["upgrade_ids"])),
            "effect_scenarios": _effect_scenarios(request, context, budget,
                                                  set(selection.strategies[0]["upgrade_ids"])),
            "portfolios": _portfolios(context, budget),
            "ranking": _ranking(context, other),
        },
        "after": {"upgrade_ids": sorted(selected), "frames": frames["after"]},
        "comparison": [
            {"key": key, "label": label, "unit": unit, "baseline": metrics["baseline"][key],
             "after": metrics["after"][key],
             "delta": round(metrics["after"][key] - metrics["baseline"][key], 3),
             "provenance": "MODELLED_OUTPUT"}
            for key, (label, unit) in METRIC_LABELS.items()
        ],
        "strategies": list(selection.strategies),
        "drainage": {side: report.drainage(run) for side, run in runs.items()},
        "affected_assets": {side: affected(side) for side in runs},
        "dependencies": links,
        "cascade_events": {side: report.events(context, network, run, links)
                           for side, run in runs.items()},
        "accessibility": {side: report.accessibility(context, network, run)
                          for side, run in runs.items()},
        "recovery": recovered,
        "choke_points": report.choke_points(context),
        "indicators": {"air_quality": runs["baseline"].air_quality},
        "provenance_summary": provenance.of_graph(context.graph),
        "equity": _equity(request, context, other, budget, set(selection.strategies[0]["upgrade_ids"])),
        "assumptions": _assumptions(request, context),
        "limitations": list(dataset.limitations) or LIMITATIONS,
        "validation_status": "NOT_VALIDATED",
        "warnings": [
            "Screening-level prototype: not a calibrated flood forecast, flood depth or live warning.",
            "Road blocking is a modelled disruption proxy, not observed flooding.",
        ],
    }
