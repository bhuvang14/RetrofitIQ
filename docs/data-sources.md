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

## Bundled data files and map services

| File or service | Source | Licence |
|---|---|---|
| `geospatial/koramangala_80ft_real.json` | OpenStreetMap and OpenCity drain layers, built by `geospatial/build_corridor.py`; engineering values assumed | ODbL (OpenStreetMap); drain layers reported public domain |
| `geospatial/bengaluru_80ft_road_corridor.json` | Invented by the team; no external source | The repository's own; no licence chosen yet |
| `geospatial/upgrades_real.json`, `geospatial/upgrades.json` | Cost figures below, or assumed | Cited news figures; no dataset licence applies |
| `geospatial/valley/*` | As listed in its `manifest.json` | As above |
| `geospatial/city/city.sqlite.gz` | As listed in `geospatial/city/manifest.json` | As above |
| `geospatial/city/shapes.sqlite` | OpenStreetMap building outlines and streets | ODbL |
| `frontend/public/tiles/city.pmtiles` | Drains and facilities from the city store, tertiary drains from OpenCity, cut by `geospatial/build_tiles.py`; no checksum recorded | ODbL (facilities); drain layers reported public domain |
| `tile.openstreetmap.org` (street map, online only) | Fetched at view time, not stored | ODbL data; the public tile server has a [usage policy](https://operations.osmfoundation.org/policies/tiles/) and no uptime promise |
| `tiles.openfreemap.org` (3D buildings, online only) | Fetched at view time, not stored | OpenStreetMap data (ODbL), OpenMapTiles schema, attribution shown on the map |

The drain layers' licence is recorded as "reported" because nobody has confirmed it on the dataset page. Files built from OpenStreetMap are derived databases under ODbL: sharing them requires attribution and the same licence for the data.

## Upgrade cost figures (retrieved 2026-12-16)

Screening estimates only. None is a quotation or a schedule-of-rates figure. Drain upgrades carry the class `ESTIMATED_ATTRIBUTE`; the substation and every synthetic-corridor cost carry `USER_ASSUMPTION`.

| Figure used | Published statement | Source |
|---|---|---|
| Base, Rs 10.7 crore per km | Government plan for about 90 km of concrete retaining walls on stormwater drains at Rs 962 crore | [Citizen Matters, 1 December 2021](https://citizenmatters.in/cag-report-stormwater-drains-master-plan-encroachment/) |
| Low, Rs 3.9 crore per km | BBMP had remodelled 428 km of its 842 km network, spending Rs 1,658 crore | [Newslaundry, 13 September 2022](https://www.newslaundry.com/2023/12/15/2023/12/07/2022/09/13/bengaluru-floods-anatomy-of-a-drainage-system-gone-horribly-wrong) |
| High, Rs 11.3 crore per km | Rs 4,670 crore estimated to complete the remaining 414 km | Same article |

Limits: these are city-wide averages covering different work, years and drain sizes, not costed for this corridor. They are not adjusted for inflation. The reach length is the straight-line distance between the assumed drain points (160 to 220 m).

Not sourced, so assumed: substation hardening (Rs 32 lakh, range 16 to 64 lakh).

## Nature-based measures (assumed, no source)

No published Bengaluru or Indian figure for the cost or the hydrological effect of these measures was verified, so every value below is `USER_ASSUMPTION`. Site space, soil infiltration and maintenance are not checked.

| Measure | Where | Runoff kept out, low / base / high | Added storage m3 | Cost, Rs lakh |
|---|---|---|---|---|
| Bioswale | drain D1 catchment | 10% / 20% / 35% | 15 / 30 / 60 | 15 / 30 / 60 |
| Permeable paving | drain D2 catchment | 10% / 25% / 40% | none | 40 / 80 / 160 |
| Retention buffer | drain D6 | 0% / 5% / 10% | 80 / 150 / 250 | 60 / 120 / 240 |

## People relying on each facility (assumed, no source)

Used only for equity weighting and the "people affected" figure. `USER_ASSUMPTION`, set by service type: not enrolment, patient or census data. No Census or WorldPop figure is used.

| Service | Low | Base | High |
|---|---|---|---|
| Hospital | 300 | 600 | 1,200 |
| Clinic | 75 | 150 | 300 |
| School | 250 | 500 | 1,000 |

## Valley network (Koramangala-Challaghatta, built 2026-12-17)

Files in `geospatial/valley/`; checksums and source addresses in `manifest.json` there. Not offered in the app.

| Value | Class | How it is set |
| --- | --- | --- |
| Drain, road, facility and substation positions; names; road connectivity | `REAL_SOURCE_GEOMETRY` | OpenCity primary and secondary drain layers; OpenStreetMap, Geofabrik southern-zone extract |
| Which drains belong to the valley | derived, no boundary file | The connected primary and secondary lines that include the 80 Feet Road corridor; line ends within 15 m are joined |
| Area covered | derived | Ground within 1,000 m of those lines |
| Reach length | `ESTIMATED_ATTRIBUTE` | Cut at junctions and about 200 m; longer where a source line has few vertices |
| Flow direction | `USER_ASSUMPTION` | Shortest route to the eastern end of the primary drain. No terrain data. Lines that close a loop are dropped |
| Catchment area | `USER_ASSUMPTION` | 1,000 m strip along each reach |
| Capacity | `USER_ASSUMPTION` | Sized for everything upstream at 20 mm/h (secondary) or 30 mm/h (primary) |
| Storage | `USER_ASSUMPTION` | 1 m3 per metre of drain |
| Road entry | `SYNTHETIC_ASSET` | One gateway node joined to the main roads leaving the area |
| Power links | `USER_ASSUMPTION` | Each facility uses its nearest substation |

Left out: tertiary drains, lakes, roads below tertiary class, and sites mapped as OpenStreetMap relations. A site mapped twice appears twice. The licence of the drain layers is as reported and has not been re-checked on the dataset page.

**Valley results are not findings.** Because capacity is set by a design rule, nothing overflows at 20 mm and hundreds of drains do at 30 mm. That step comes from the assumption, not from Bengaluru.

## City store (all of Bengaluru, built 2026-12-17)

Files in `geospatial/city/`; checksums and source addresses in `manifest.json` there. 167 derived catchments, 3,786 drain reaches, 13,331 road points, 3,226 facilities, 187 substations and 5,605 tertiary drain lines.

Values are classed as in the valley network above, with these differences:

| Value | Class | How it is set |
| --- | --- | --- |
| Catchments | derived, no boundary file | One connected group of primary and secondary drain lines each; line ends within 15 m are joined |
| Flow direction | `USER_ASSUMPTION` | Shortest route to the drain point furthest from 12.9716 N, 77.5946 E. No terrain data |
| Road entry | `SYNTHETIC_ASSET` | One gateway node per run, joined to the roads that leave the catchment |
| Tertiary drains | context only | Count and length, given to the nearest catchment within 1,000 m; lines further away are not counted |
| Road betweenness | computed | 400 sampled sources, fixed seed; used only to order tied choke points |
| Substation labels on screen | derived | Named after the nearest named road, which is not the substation's name |

A facility or road within 1,000 m of two catchments belongs to both, so catchment totals must not be added up. Results are screening estimates with the same limits as the valley.

### Areas and 3D views

`geospatial/city/shapes.sqlite` holds 406,764 building outlines and 77,365 streets near the mapped drains, from the same OpenStreetMap extract (ODbL), built with `geospatial/build_shapes.py`. Outlines and streets are mapped; most building heights are assumed at 3 floors, and a facility with no mapped building nearby is drawn as a plain block. Upgrade options and costs in an opened area are generated by rule (ADR-016), and nobody has checked any individual area.

