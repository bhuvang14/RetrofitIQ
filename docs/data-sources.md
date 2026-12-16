# Bengaluru Data Sources and Data-Readiness Procedure

## Do not select the study area by reputation alone

Choose the smallest contiguous micro-area where usable road geometry, drainage context, flood-context points and at least one public facility overlap and can be reviewed. A practical scope target is approximately 1–3 km², but it is not a claim of a hydrological boundary.

Before freezing the area, inspect each downloaded source for:
- Publisher, source URL, licence and retrieval date.
- Source vintage and attribute definitions.
- CRS and coordinate units.
- Geometry types and invalid geometries.
- Feature counts and geographic bounds.
- Topology and layer overlap.
- Whether the source supports the intended use.

## Candidate sources to verify

The project blueprint identifies these as candidate sources; the team must verify current availability, downloads, licences and local coverage before use:

| Data need | Candidate source | Important limitation |
|---|---|---|
| Stormwater drain geometry | OpenCity/BBMP/KSRSAC drain KML layers | Published linework does not establish flow direction, invert, depth, capacity or as-built status. |
| Flood context | OpenCity/KSRSAC flooding locations, vulnerable points and low-lying areas | Contextual/historical points are not live flood observations or depth measurements. |
| Road geometry | OpenCity/BBMP road centrelines and OpenStreetMap | Check network connectivity, direction/access attributes, vintage and attribution/licence. |
| Drain width estimates | WELL Labs Bengaluru storm-drain width estimates | Treat as estimated, not field-verified cross-section; do not infer safe capacity from width alone. |
| Runoff coefficients | WELL Labs Bengaluru runoff coefficients by land use | Verify category mapping and methodology; not local field calibration. |
| Land use | BDA/KSRSAC Bengaluru land-use maps | Verify vintage, legend and coverage of the chosen area. |
| Rainfall context | Karnataka Water Data Portal, IMD gridded rainfall, NASA GPM IMERG | Regional/daily or coarse-grid data are not street-level rainfall measurements. User-defined events must be labelled as assumptions. |
| Terrain context | Copernicus GLO-30 or Bhuvan CartoDEM | Broad terrain context only; do not infer curb-level ponding, drain invert or flood depth. |
| Public facilities | OpenStreetMap amenities or a verified public dataset | Verify facility type, location and access tags. |

## Rainfall resolution warning

Daily gridded rainfall and coarse satellite rainfall products are not neighbourhood or street-scale observations. They can provide regional context or help select plausible tests. The interactive rainfall event must be labelled as a user-defined scenario unless the team verifies a suitable gauge/design-storm input.

## Area selection gate

Suggested candidate scoring (human-reviewed, not a flood-risk rating):
- Drain coverage and topology: 30%.
- Flood-context point relevance: 25%.
- Road graph completeness: 20%.
- Facilities: 15%.
- Land-use/catchment support: 10%.

A human must inspect the candidate on a map. A score does not certify flood risk.

## Required manifest

Store `data/manifest.json` or `simulation-engine/data/manifest.json` with, at minimum:

`area_id`, `source_id`, `layer_name`, `source_url`, `publisher`, `license`, `retrieved_at`, `source_vintage`, `original_crs`, `processing_steps`, `feature_count`, `provenance_class`, `synthetic_flag`, `limitations`, `sha256`.

Pin downloaded data snapshots during the hackathon. Do not silently replace source files. Keep raw local-only/licence-restricted files out of public commits; commit small permitted fixtures and the manifest.
