"""Record the three demo scenarios as the offline fallback in docs/demo/.

    python backend/tools/record_demo.py

No server and no network: it calls the same service the API uses. The output is
one JSON result per scenario and a self-contained index.html.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.datasets import DATASETS  # noqa: E402
from app.models import SimulateRequest  # noqa: E402
from app.presets import PRESETS  # noqa: E402
from app.simulate import run_simulation  # noqa: E402

AREA = "koramangala_80ft_real"
NAMES = ["heavy_rain", "storm", "hot_still_day"]
OUTPUT = Path(__file__).resolve().parents[2] / "docs" / "demo"


def request_for(name: str) -> dict:
    preset = next(p for p in PRESETS if p["preset"] == name)
    request = {
        "area_id": AREA,
        "preset": name,
        "rainfall": {"rain_depth_mm": preset["rain_depth_mm"],
                     "duration_hours": preset["duration_hours"],
                     "source_class": "USER_ASSUMPTION"},
        "budget_inr": DATASETS[AREA].default_budget_inr,
    }
    for key in ("temperature_c", "wind_speed_kmh", "aqi"):
        if preset[key] is not None:
            request[key] = preset[key]
    return SimulateRequest.model_validate(request).model_dump(exclude_none=True)


def record() -> dict:
    return {name: run_simulation(request_for(name)) for name in NAMES}


def _table(head, rows) -> str:
    def line(cells, tag):
        return "<tr>" + "".join(f"<{tag}>{html.escape(str(c))}</{tag}>" for c in cells) + "</tr>"

    return "<table>" + line(head, "th") + "".join(line(row, "td") for row in rows) + "</table>"


def _section(name: str, result: dict) -> str:
    preset = next(p for p in PRESETS if p["preset"] == name)
    chosen = [o for o in result["intervention"]["options"] if o["selected"]]
    lost = {side: ", ".join(f["label"] for f in result["accessibility"][side]["facilities"] if f["lost"])
            for side in ("baseline", "after")}
    return "".join([
        f"<h2>{html.escape(preset['label'])}</h2>",
        f"<p>{html.escape(preset['description'])} Run {result['run_id']}.</p>",
        _table(["Input", "Value", "Unit"], [[i["name"], i["value"], i["unit"] or ""]
                                            for i in result["inputs"] if i["value"] is not None]),
        "<h3>Before and after (modelled)</h3>",
        _table(["Measure", "Baseline", "After upgrades"],
               [[m["label"], m["baseline"], m["after"]] for m in result["comparison"]]),
        f"<p>Facilities lost before: {html.escape(lost['baseline'] or 'none')}. "
        f"After: {html.escape(lost['after'] or 'none')}.</p>",
        "<h3>Selected upgrades (estimated costs, not quotes)</h3>",
        _table(["Upgrade", "Cost INR", "Low", "High", "Source class", "Basis"],
               [[o["label"], o["cost_inr"], o["cost_low_inr"], o["cost_high_inr"], o["cost_provenance"],
                 o["cost_basis"]] for o in chosen]),
        _table(["Cost case", "Service loss after", "Spent INR", "Plan changes?"],
               [[c["label"], c["service_loss_after"], c["spent_inr"], "yes" if c["plan_changed"] else "no"]
                for c in result["intervention"]["cost_scenarios"]]),
        "<h3>Strategies</h3>",
        _table(["Strategy", "Cost INR", "Service loss after"],
               [[s["label"], s["cost_inr"], s["service_loss_after"]] for s in result["strategies"]]),
        "<h3>Top choke points</h3>",
        _table(["Asset", "Service loss if it alone fails"],
               [[c["label"], c["score"]] for c in result["choke_points"][:5]]),
    ])


def page(results: dict) -> str:
    first = next(iter(results.values()))
    limits = "".join(f"<li>{html.escape(x)}</li>" for x in first["limitations"])
    return (
        "<!doctype html><html lang='en'><meta charset='utf-8'><title>RetrofitIQ recorded results</title>"
        "<style>body{font:15px sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem}"
        "table{border-collapse:collapse;margin:.5rem 0}td,th{border:1px solid #ccc;padding:3px 8px;"
        "text-align:left}.banner{background:#fff3cd;padding:8px}</style>"
        "<p class='banner'>Screening-level prototype. Synthetic corridor data. Not a forecast. "
        f"Recorded results, not a live run. Model {first['model_version']}, dataset "
        f"{first['dataset_version']}.</p><h1>RetrofitIQ: recorded demo scenarios</h1>"
        f"<h2>Limitations</h2><ul>{limits}</ul>"
        + "".join(_section(name, result) for name, result in results.items())
        + "</html>\n"
    )


def as_json(result: dict) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    results = record()
    for name, result in results.items():
        (OUTPUT / f"{name}.json").write_text(as_json(result), encoding="utf-8", newline="\n")
        summary = next(m for m in result["comparison"] if m["key"] == "service_loss")
        print(name, "service loss", summary["baseline"], "->", summary["after"], "spent",
              result["intervention"]["spent_inr"], "upgrades", result["after"]["upgrade_ids"],
              "top", result["choke_points"][0]["label"],
              "lost", result["comparison"][1]["baseline"], "->", result["comparison"][1]["after"],
              "blocked", result["comparison"][2]["baseline"], "->", result["comparison"][2]["after"],
              "overflow", result["comparison"][3]["baseline"], "->", result["comparison"][3]["after"],
              "crew", result["comparison"][5]["baseline"], "->", result["comparison"][5]["after"],
              [(s["label"], s["service_loss_after"], s["cost_inr"]) for s in result["strategies"]])
    (OUTPUT / "index.html").write_text(page(results), encoding="utf-8", newline="\n")
