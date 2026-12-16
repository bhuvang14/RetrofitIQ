"""Print how the recommended upgrades respond to +/-25% thresholds and costs.

    python backend/tools/sensitivity.py [request.json]

Without a file it uses contracts/simulate-mock-request.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "backend"))

from app.models import SimulateRequest  # noqa: E402
from app.sensitivity import run_sensitivity  # noqa: E402


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "contracts" / "simulate-mock-request.json"
    request = SimulateRequest(**json.loads(source.read_text(encoding="utf-8"))).model_dump(exclude_none=True)
    report = run_sensitivity(request)
    print(f"Selected: {report['upgrade_ids'] or 'nothing'} (service loss {report['service_loss_after']:g})")
    for row in report["variations"]:
        flag = "CHANGES" if row["selection_changed"] else "same"
        print(f"  {row['parameter']:<28} {row['change_percent']:+d}%  {flag:<8} {row['upgrade_ids']}")
    print("Selection is stable." if report["stable"] else "Selection depends on these assumptions.")


if __name__ == "__main__":
    main()
