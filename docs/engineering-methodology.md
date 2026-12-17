# Engineering Methodology and Model Boundary

## As implemented

This file is the original method design. The engine differs from it in three ways: rain is one depth over one duration at constant intensity (not a series of blocks or time steps, sections 2 and 5); upgrades are drain enlargement, substation hardening and three nature-based measures (not the three types in section 9); and facility access, heat, wind and air-quality rules were added. Where they differ, the code in `simulation-engine/src/` is what runs.

## 1. Model boundary

The prototype is a **screening-level event scenario model**. It estimates catchment runoff from a configured rainfall profile, routes volumes through an explicitly directed drainage graph with assumed capacities/storage, flags explicitly linked road assets using a visible threshold, and evaluates road-network reachability.

It is not a calibrated SWMM model, a 1D/2D hydraulic solver, a flood-depth model, a real-time warning system or a validated flood forecast.

## 2. Inputs and units

| Input | Unit | Validation / provenance |
|---|---|---|
| Rainfall intensity per block | mm/hour | finite and >= 0; user assumption or sourced input |
| Rainfall block duration | minutes | > 0 |
| Catchment area | hectares (ha) | > 0; convert at ingestion boundary |
| Runoff coefficient C | dimensionless | 0 <= C <= 1; source-derived or labelled assumption |
| Drain capacity | m³/s | assumption unless verified hydraulic data exists |
| Node storage capacity | m³ | assumption unless documented otherwise |
| Simulation time step | seconds | > 0; units must be consistent |
| Road graph edge weight | metres | projected geometry or trusted length attribute |

## 3. Rational Method: peak runoff screening estimate

For a small catchment under approximately uniform rainfall intensity over a duration at least as long as the time of concentration:

`Q = 0.00278 × C × i × A`

Where `Q` is estimated peak discharge in m³/s, `C` is dimensionless runoff coefficient, `i` is rainfall intensity in mm/hour, and `A` is catchment area in hectares.

This is a peak-flow screening estimate, not a full hydrograph. Its assumptions and applicability limitations must be stated. Do not use it to imply calibrated local flood prediction.

## 4. Event runoff volume

For each catchment `c` and rainfall block `k`:

- `rain_depth_mm = intensity_mm_h × duration_hours`
- `runoff_volume_m3 = C × rain_depth_mm × area_ha × 10`
- `average_runoff_rate_m3_s = runoff_volume_m3 / duration_seconds`

The factor 10 converts millimetres over hectares to cubic metres: 1 mm over 1 ha = 10 m³. Use consistent units in code and tests.

## 5. Simplified drainage bucket balance

Route runoff through an explicitly directed acyclic graph in topological order. For each node/time step:

```text
available_m3 = prior_storage_m3 + local_runoff_m3 + upstream_delivered_m3
pipe_limit_m3 = pipe_capacity_m3_per_s * dt_seconds
passed_m3 = min(available_m3, pipe_limit_m3)
remaining_m3 = available_m3 - passed_m3
new_storage_m3 = min(remaining_m3, node_storage_capacity_m3)
overflow_m3 = max(0, remaining_m3 - new_storage_m3)
```

This is a simplified bucket/reservoir routing model. It does not represent pressurised pipe hydraulics, backwater, surcharge, dynamic-wave routing, inlet capture, infiltration dynamics or surface flow routing.

Every terminal node must connect to an explicit outfall/boundary-discharge edge with declared capacity, or be reported as a closed boundary. For a branching graph, define split fractions that sum to 1.0. For the hackathon, a small directed tree with merging upstream branches is easier to audit.

## 6. Drainage graph construction rules

- Preserve source feature IDs and create stable internal asset IDs.
- Create junction nodes only at verified shared endpoints or manually reviewed intersections.
- A geometric crossing is not automatically a hydraulic connection.
- Line vertex order does not prove flow direction.
- Direction must come from documented attributes, reviewed flow/elevation evidence, or an explicitly labelled synthetic assumption.
- Reject/quarantine cycles and ambiguous direction if the selected solver requires a DAG.
- Store `direction_source`, `direction_confidence` and capacity provenance.
- Estimated drain width alone is insufficient to infer a safe hydraulic capacity.
- If published geometry cannot support a defensible hydraulic graph, show it as contextual map data and use a separately labelled synthetic directed graph for the simulation.

## 7. Infrastructure dependency model

Keep separate representations:

1. **Hydraulic graph:** drainage junctions as nodes and directed drainage segments as edges.
2. **Road graph:** road intersections as nodes and road links as weighted edges.
3. **Cross-system dependency table:** explicit overflow-zone/drain-node to road-link associations.
4. **Service-access analysis:** one selected origin to selected facility nodes through the road graph.

Do not create a single graph that connects every nearby feature to every other feature. Cross-system associations are model rules or reviewed spatial links, not proof of hydraulic causation.

## 8. Road-impact proxy and accessibility

Use a transparent rule such as:

`road_disrupted = linked_overflow_m3 >= configured_threshold_m3`

The threshold is a user/model assumption, not a measured flood-depth criterion. Present results as **modelled disruption flag** or **potential access constraint under this scenario**, not “road flooded”.

For accessibility:
- Use road length in metres as the initial edge weight.
- In a scenario graph, remove disrupted links or assign a clearly documented high cost.
- Compare baseline and scenario shortest paths to selected facilities.
- Report reachable count, unreachable facility IDs and path-length change.
- Do not label path length as travel time unless speed/traffic assumptions are separately declared.

## 9. Intervention variants

Initial intervention types:

- `INCREASE_DRAIN_CAPACITY`: override a selected edge capacity or apply an explicit multiplier.
- `ADD_NODE_STORAGE`: increase storage at a selected node.
- `REDUCE_RUNOFF_COEFFICIENT`: change the effective runoff coefficient for a selected catchment.

Each intervention creates a new scenario variant. Keep rainfall, topology and all unrelated parameters constant when comparing runs. The baseline must remain unchanged. If baseline overflow is zero, relative percentage reduction is `not_applicable`, not a divide-by-zero calculation.

Keep intervention cost separate from modelled engineering benefit. A cost may be source-backed or labelled `USER_ASSUMPTION` / illustrative. A rupees-per-cubic-metre comparison is not a verified economic benefit.

## 10. Required validation tests

- Increasing rainfall intensity or catchment area with other inputs fixed must not reduce estimated runoff.
- Reject runoff coefficient outside [0, 1], NaN and infinity.
- Increasing pipe capacity must not increase modelled overflow in the simplified model.
- Increasing storage must not increase overflow.
- Mass balance must hold within numerical tolerance: input runoff = outlet discharge + ending storage change + surface overflow.
- Reject missing node IDs, duplicate asset IDs, unsupported directed cycles and invalid split fractions.
- Identical overflow input and dependency links must produce identical road flags.
- Removing a road edge must not create new reachable paths in a static graph.
- Applying an intervention must not mutate the baseline or unrelated assets.
- Same dataset version + scenario + model version must reproduce the same result within tolerance.
