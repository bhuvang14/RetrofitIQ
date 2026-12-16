"""The single place that imports the simulation engine (never modified here)."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parents[2] / "simulation-engine"
sys.path.insert(0, str(ENGINE_ROOT))

from src import (adaptation_sim, cascade_engine, config, hazard_model,  # noqa: E402
                 heat_model, scenario)


def _source_hash() -> str:
    digest = hashlib.sha256()
    for path in sorted((ENGINE_ROOT / "src").glob("*.py")):
        digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()[:8]


# changes whenever the engine code changes, so results stay traceable
MODEL_VERSION = f"cascade_engine-{_source_hash()}"

__all__ = ["ENGINE_ROOT", "MODEL_VERSION", "adaptation_sim", "cascade_engine", "config", "hazard_model",
           "heat_model", "scenario"]
