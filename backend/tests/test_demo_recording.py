"""The committed offline fallback must match what the model produces now."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import record_demo  # noqa: E402


def test_recorded_demo_results_are_current():
    for name, result in record_demo.record().items():
        saved = (record_demo.OUTPUT / f"{name}.json").read_text(encoding="utf-8")
        assert saved == record_demo.as_json(result), "run: python backend/tools/record_demo.py"
    saved = (record_demo.OUTPUT / "index.html").read_text(encoding="utf-8")
    assert saved == record_demo.page(record_demo.record())
