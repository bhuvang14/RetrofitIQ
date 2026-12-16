# Data Provenance Register

Do not add a dataset to the demo without recording its source and limitations. Keep a machine-readable manifest at `data/manifest.json` or here in `manifest.json` and link it from the UI.

## Required fields per layer

- `area_id`
- `source_id`
- `layer_name`
- `source_url`
- `publisher`
- `license`
- `retrieved_at`
- `source_vintage`
- `original_crs`
- `processing_steps`
- `feature_count`
- `provenance_class`
- `synthetic_flag`
- `limitations`
- `sha256`

## Classification vocabulary

- `REAL_SOURCE_GEOMETRY`
- `ESTIMATED_ATTRIBUTE`
- `SYNTHETIC_ASSET`
- `USER_ASSUMPTION`
- `MODELLED_OUTPUT`

## Current status

No source datasets are certified or included by this bootstrap package. The team must download, inspect, license-check and pin selected files before claiming a study area is data-ready. See `../../docs/data-sources.md` for candidate sources and selection procedure.
