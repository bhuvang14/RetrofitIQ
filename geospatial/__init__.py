"""Geospatial demo data: a small Bengaluru corridor and its loaders.

See ``README.md`` for the provenance legend and the data-file contract.
"""

from .loader import (
    DATA_FILE,
    GEOSPATIAL_DIR,
    PROVENANCE_CLASSES,
    ProvenanceError,
    load_corridor,
    load_network,
    load_upgrades,
    validate,
)

__all__ = [
    "DATA_FILE",
    "GEOSPATIAL_DIR",
    "PROVENANCE_CLASSES",
    "ProvenanceError",
    "load_corridor",
    "load_network",
    "load_upgrades",
    "validate",
]
