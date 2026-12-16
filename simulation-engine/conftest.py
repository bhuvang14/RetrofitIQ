"""Make the repository root importable so ``from src import ...`` works.

pytest loads this file before collecting tests, so running ``pytest`` from the
repository root (or from ``simulation-engine/``) both resolve the same modules.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

for path in (ROOT, HERE):
    if path not in sys.path:
        sys.path.insert(0, path)
