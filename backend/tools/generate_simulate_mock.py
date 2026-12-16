"""Build the POST /api/simulate example files by running the engine unchanged.

The corridor network, upgrade costs and upgrade choice below are synthetic.
Every state and volume in the frames comes from ``simulation-engine/src``.

    python backend/tools/generate_simulate_mock.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True  # leave the engine folder untouched
sys.path.insert(0, str(ROOT / "simulation-engine"))

import networkx as nx  # noqa: E402

from src import cascade_engine, config, hazard_model  # noqa: E402

REQUEST = {
    "area_id": "synthetic_corridor_01",
    "rainfall": {
        "rain_depth_mm": 60,
        "duration_hours": 1,
        "runoff_coefficient": 0.7,
        "source_class": "USER_ASSUMPTION",
    },
    "budget_inr": 3_000_000,
}

SYNTHETIC = "SYNTHETIC_ASSET"
ASSUMED = "USER_ASSUMPTION"

# id, kind, label, x, y (schematic drawing positions)
ASSETS = [
    ("entry", "entry", "Corridor entry", 60, 210),
    ("R1", "road", "Road segment 1", 200, 210),
    ("R2", "road", "Road segment 2", 360, 210),
    ("R3", "road", "Road segment 3", 520, 210),
    ("R4", "road", "Road segment 4", 680, 210),
    ("clinic", "facility", "Clinic", 360, 90),
    ("school", "facility", "School", 520, 90),
    ("hospital", "facility", "Hospital", 820, 210),
    ("D1", "drain", "Drain 1 (head)", 680, 330),
    ("D2", "drain", "Drain 2", 520, 330),
    ("D3", "drain", "Drain 3 (pumped outlet)", 280, 330),
    ("SS1", "power", "Substation", 200, 90),
]

# drain: (capacity m3/s, storage m3, own catchment ha, upstream, downstream)
DRAINS = {
    "D1": (0.25, 100.0, 3.0, None, "D2"),
    "D2": (0.40, 100.0, 2.0, "D1", "D3"),
    "D3": (0.40, 100.0, 1.0, "D2", None),
}
ROAD_DRAIN = {"R1": "D3", "R2": "D3", "R3": "D2", "R4": "D1"}
FACILITY_ROAD = {"clinic": "R2", "school": "R3", "hospital": "R4"}
POWERED = ["D3", "clinic", "school", "hospital"]

# upgrade id, target drain, label, illustrative cost
OPTIONS = [
    ("upgrade_D1", "D1", "Enlarge Drain 1", 2_000_000),
    ("upgrade_D2", "D2", "Enlarge Drain 2", 2_500_000),
]
# assumed: hand-picked for the mock; no selection algorithm exists yet
SELECTED = {"upgrade_D2"}

STEP_LABELS = {
    "t0_baseline": "t0 · Before the storm",
    "t1_direct_stress": "t1 · Drains under load",
    "t2_cascade": "t2 · Roads and access",
    "t3_service_impact": "t3 · Services lost",
}


def build_graph() -> nx.Graph:
    graph = nx.Graph()
    graph.add_node("entry", layer="road")
    for road, drain in ROAD_DRAIN.items():
        graph.add_node(road, layer="road", drain=drain)
    for upgrade_id, target, _label, _cost in OPTIONS:
        graph.add_node(target, upgrade=upgrade_id)
    for name, (capacity, storage, area, upstream, downstream) in DRAINS.items():
        graph.add_node(name, layer="drainage", capacity_m3s=capacity, storage_m3=storage,
                       area_ha=area, upstream=upstream, downstream=downstream)
    graph.nodes["D3"]["node_type"] = config.PUMP_NODE_TYPE
    graph.add_node("SS1", layer="power", capacity_mw=5.0, load_mw=3.0)
    for name, road in FACILITY_ROAD.items():
        graph.add_node(name, layer="critical_service", service_type=name, road=road)

    nx.add_path(graph, ["entry", "R1", "R2", "R3", "R4"])
    for name, road in FACILITY_ROAD.items():
        graph.add_edge(road, name)
    # "link" keeps dependency edges out of the road reachability walk
    for road, drain in ROAD_DRAIN.items():
        graph.add_edge(road, drain, link="drain")
    nx.add_path(graph, ["D1", "D2", "D3"], link="flow")
    for dependent in POWERED:
        graph.add_edge("SS1", dependent, link="power")
    return graph


def attribute(name, value, unit, provenance=ASSUMED):
    return {"name": name, "value": value, "unit": unit, "provenance": provenance}


def network_block() -> dict:
    assets = []
    for asset_id, kind, label, x, y in ASSETS:
        attributes = []
        if asset_id in DRAINS:
            capacity, storage, area, _up, _down = DRAINS[asset_id]
            attributes = [
                attribute("capacity", capacity, "m3/s"),
                attribute("storage", storage, "m3"),
                attribute("catchment area", area, "ha"),
            ]
        elif kind == "facility":
            weight = config.DEFAULT_PRIORITY_WEIGHTS[asset_id]
            attributes = [attribute("priority weight", weight, None)]
        assets.append({"asset_id": asset_id, "kind": kind, "label": label, "x": x, "y": y,
                       "provenance": SYNTHETIC, "attributes": attributes})

    roads = ["entry", "R1", "R2", "R3", "R4"]
    pairs = [(a, b, "road") for a, b in zip(roads, roads[1:])]
    pairs += [(road, name, "access") for name, road in FACILITY_ROAD.items()]
    pairs += [("D1", "D2", "drain_flow"), ("D2", "D3", "drain_flow")]
    pairs += [(drain, road, "road_drain") for road, drain in ROAD_DRAIN.items()]
    pairs += [("SS1", dependent, "power") for dependent in POWERED]
    links = [{"from": a, "to": b, "kind": kind, "provenance": SYNTHETIC} for a, b, kind in pairs]
    return {"layout": "SCHEMATIC", "assets": assets, "links": links}


def finite(value):
    return round(value, 3) if math.isfinite(value) else None


def frames(result) -> list:
    """Reshape the engine's step results into one full asset snapshot per step."""
    direct = result.steps["t1_direct_stress"]
    cascade = result.steps["t2_cascade"]
    impact = result.steps["t3_service_impact"]
    lost = {item["facility"]: item["reasons"] for item in impact["lost_facilities"]}

    state = {a[0]: {"state": "normal", "reasons": []} for a in ASSETS}
    out = []

    def snapshot(step):
        out.append({"step": step, "label": STEP_LABELS[step], "provenance": "MODELLED_OUTPUT",
                    "assets": json.loads(json.dumps(state))})

    snapshot("t0_baseline")

    for name, drain_state in direct["drain_states"].items():
        overflow = direct["overflow_m3"].get(name, 0.0)
        state[name] = {
            "state": drain_state,
            "reasons": ["overflow"] if overflow > 0 else [],
            "overflow_m3": finite(overflow),
            "utilisation": finite(direct["drain_utilisation"][name]),
        }
    for name, power_state in direct["power_states"].items():
        state[name]["state"] = power_state
    snapshot("t1_direct_stress")

    for road in cascade["blocked_roads"]:
        state[road] = {"state": "blocked", "reasons": [f"overflow from {ROAD_DRAIN[road]}"]}
    for reason in ("unreachable", "unpowered", "over_capacity"):
        for name in cascade[f"{reason}_facilities"]:
            state[name]["state"] = "stressed"
            state[name]["reasons"].append(reason)
    snapshot("t2_cascade")

    for name, reasons in lost.items():
        state[name] = {"state": "lost", "reasons": reasons}
    snapshot("t3_service_impact")
    return out


def metrics(result) -> dict:
    direct = result.steps["t1_direct_stress"]
    return {
        "service_loss": result.service_loss,
        "lost_facility_count": len(result.lost_facilities),
        "blocked_road_count": len(result.blocked_roads),
        "overflow_volume_m3": round(sum(result.drain_overflow_m3.values()), 3),
        "runoff_volume_m3": round(direct["runoff_volume_m3"], 3),
    }


METRIC_LABELS = {
    "service_loss": ("Service loss", "priority points"),
    "lost_facility_count": ("Facilities lost", None),
    "blocked_road_count": ("Road segments blocked (proxy)", None),
    "overflow_volume_m3": ("Drain overflow", "m3"),
    "runoff_volume_m3": ("Runoff volume", "m3"),
}


def build_response() -> dict:
    graph = build_graph()
    rain = REQUEST["rainfall"]
    hazard = hazard_model.Hazard(
        rain_depth_mm=rain["rain_depth_mm"],
        duration_hours=rain["duration_hours"],
        runoff_coefficient=rain["runoff_coefficient"],
        catchment_area_ha=sum(d[2] for d in DRAINS.values()),
    )
    before = cascade_engine.evaluate(graph, hazard)
    after = cascade_engine.evaluate(graph, hazard, upgrades=SELECTED)
    before_metrics, after_metrics = metrics(before), metrics(after)

    budget = REQUEST["budget_inr"]
    spent = sum(cost for uid, _t, _l, cost in OPTIONS if uid in SELECTED)
    options = [
        {"upgrade_id": uid, "target_asset_id": target, "label": label, "cost_inr": cost,
         "cost_provenance": ASSUMED, "selected": uid in SELECTED,
         "reason": "Selected for this example" if uid in SELECTED
         else "Does not fit in the remaining budget"}
        for uid, target, label, cost in OPTIONS
    ]

    return {
        "schema_version": "1.0.0",
        "run_id": "run_mock_001",
        "scenario_id": "scenario_mock_001",
        "status": "COMPLETED",
        "model_version": "cascade_engine-unversioned",
        "dataset_version": "synthetic-corridor-0.1",
        "request": REQUEST,
        "network": network_block(),
        "baseline": {"upgrade_ids": [], "frames": frames(before)},
        "intervention": {
            "budget_inr": budget,
            "spent_inr": spent,
            "remaining_inr": budget - spent,
            "selection_method": "MOCK_HAND_PICKED",
            "options": options,
        },
        "after": {"upgrade_ids": sorted(SELECTED), "frames": frames(after)},
        "comparison": [
            {"key": key, "label": label, "unit": unit, "baseline": before_metrics[key],
             "after": after_metrics[key], "delta": round(after_metrics[key] - before_metrics[key], 3),
             "provenance": "MODELLED_OUTPUT"}
            for key, (label, unit) in METRIC_LABELS.items()
        ],
        "assumptions": [
            "The corridor, its assets and their connections are synthetic, not surveyed Bengaluru data.",
            "Drain capacities, storage, catchment areas and priority weights are assumptions.",
            "A road is treated as blocked when its linked drain overflows by at least "
            f"{config.ROAD_OVERFLOW_THRESHOLD_M3:g} m3.",
            "An upgraded drain is treated as having unlimited capacity, which is optimistic.",
            "Upgrade costs are illustrative and have no source.",
        ],
        "warnings": [
            "Screening model only: not a calibrated flood prediction, flood depth or live warning.",
            "Road blocking is a modelled disruption proxy, not observed flooding.",
            "Example response: upgrades were hand-picked, not optimised.",
        ],
    }


def write(name: str, payload: dict) -> None:
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    (ROOT / "contracts" / name).write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    write("simulate-mock-request.json", REQUEST)
    write("simulate-mock-response.json", build_response())
