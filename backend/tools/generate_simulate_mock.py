"""Save a real backend response as the POST /api/simulate example files.

    python backend/tools/generate_simulate_mock.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "backend"))

from app.models import SimulateRequest  # noqa: E402
from app.simulate import run_simulation  # noqa: E402

REQUEST = {
    "area_id": "koramangala_80ft_synthetic",
    "rainfall": {
        "rain_depth_mm": 20,
        "duration_hours": 1,
        "runoff_coefficient": 0.7,
        "source_class": "USER_ASSUMPTION",
    },
    "budget_inr": 6_000_000,
}


def write(name: str, payload: dict) -> None:
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    (ROOT / "contracts" / name).write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    write("simulate-mock-request.json", REQUEST)
    validated = SimulateRequest(**REQUEST).model_dump(exclude_none=True)
    write("simulate-mock-response.json", run_simulation(validated))
