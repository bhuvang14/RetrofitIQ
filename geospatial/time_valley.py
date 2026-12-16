"""Time loading and evaluating the valley network: python geospatial/time_valley.py"""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "simulation-engine")]

from geospatial import build_valley, loader  # noqa: E402
from src import cascade_engine, hazard_model  # noqa: E402

PATHS = [build_valley.OUTPUT / name for name in build_valley.FILES]


def timed(label, work, repeat=5):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        value = work()
        best = min(best, time.perf_counter() - start)
    print(f"{label}: {best:.3f} s (best of {repeat})")
    return value, best


def main() -> None:
    network, _ = timed("load_network", lambda: loader.load_network(PATHS))
    nodes = network.graph.number_of_nodes()
    print(f"{nodes} nodes, {network.graph.number_of_edges()} edges, {len(network.drains)} drains")
    for depth in (0.0, 20.0, 30.0, 60.0):
        result, seconds = timed(f"evaluate at {depth:g} mm",
                                lambda: cascade_engine.evaluate(network, hazard_model.Hazard(rain_depth_mm=depth)))
        print(f"  overflowing drains {sum(v > 0 for v in result.drain_overflow_m3.values())}, "
              f"blocked roads {len(result.blocked_roads)}, lost facilities {len(result.lost_facilities)}")
    # one single-failure run per drain, road and power node; extrapolated, not run
    assets = sum(d["layer"] in ("drainage", "road", "power") for _, d in network.graph.nodes(data=True))
    print(f"cascade_scores would need {assets} runs, roughly {assets * seconds:.0f} s")


if __name__ == "__main__":
    main()
