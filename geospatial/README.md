# Geospatial demo data

A small, self-contained demo corridor for the RetrofitIQ simulation engine, plus
a loader that turns it into the exact layered `networkx` graph the engine already
consumes (`simulation_engine/src/hazard_model.network_from_graph`).

## Files

| File | Purpose |
| --- | --- |
| `bengaluru_80ft_road_corridor.json` | 25-node / 32-edge corridor dataset (drainage, road, power, critical-service layers). |
| `loader.py` | `load_corridor()` → layered `networkx.Graph`; `load_network()` → `hazard_model.Network`; `load_upgrades()` → upgrade catalogue. |
| `upgrades.json` | 10 upgrades (`id`, `node`, `type`, `description`, `cost_inr`). |
| `__init__.py` | Package re-exports. |

## The corridor

**Name:** 80 Feet Road, Koramangala 4th Block, Bengaluru.

> The corridor **name** refers to a real road, but **every value in this folder
> is synthetic demo data.** No municipal, survey, tender or vendor source was
> used, and none is cited, because none was available. Do not treat any number
> here as a measurement or an estimate.

**Layers and counts (25 nodes):**

- **drainage** (7): a single upstream→downstream chain
  `dr_koramangala_head → dr_sona_jn → dr_forum_mall → dr_5th_block → dr_80ft_4thblk → dr_stp_inlet → dr_outlet`.
  `dr_forum_mall` carries a pump (`node_type="pump"`) fed by `pw_koramangala_sub`.
- **road** (11): a 6-node corridor spine plus 5 facility spurs.
- **power** (2): `pw_koramangala_sub`, `pw_stp_sub`.
- **critical_service** (5): hospital (10), clinic (8), school (6), shelter (5),
  water_station (4).

**Entry road:** `rd_entry_north`, marked the way the engine expects — the
road-to-road edge `rd_entry_north → rd_sona` carries `entry=True`, so
`network_from_graph` resolves `entry_node` to `rd_entry_north`. The name is also
recorded in `corridor.entry_road` for tooling that reads the JSON directly.

## Provenance

Every value in the data file is labelled with exactly one provenance class from
the project's canonical data-honesty vocabulary (`PROJECT_CONTEXT.md`).
The loader refuses to build a graph if any value is unlabelled
(`loader.validate` raises `ProvenanceError`).

| Class | Used for |
| --- | --- |
| `USER_ASSUMPTION` | Team-selected parameters and modelling choices: drain direction (`upstream`/`downstream`), capacities, storage, areas, power load, and the cross-system links (road→drain, dependent→power, road→facility). |
| `SYNTHETIC_ASSET` | Generated prototype assets, identities and dataset structure: ids, names, geometry, upgrade ids, and the `layer`/`link`/`kind`/`entry` schema keys. |
| `ESTIMATED_ATTRIBUTE` | Derived, not field-verified: `priority_weight` mirrors `simulation-engine/src/config.DEFAULT_PRIORITY_WEIGHTS`. |

`REAL_SOURCE_GEOMETRY` and `MODELLED_OUTPUT` are intentionally unused here:
nothing in this folder comes from a documented source, and modelled outputs
only appear at runtime. The full vocabulary is listed in the data file under
`provenance_vocabulary`.

In the JSON, each node and edge is `{ id/source/target, layer, attributes,
provenance }`, where `provenance` maps every key in `attributes` to one of the
classes above. Per-attribute provenance is preserved on the loaded graph under
`graph.graph["provenance"]` and `graph.graph["edge_provenance"]`.

## Usage

```python
from geospatial.loader import load_corridor, load_network, load_upgrades
from src.hazard_model import Hazard
from src import cascade_engine

# Layered networkx graph, same shape as tests/network_fixture.base_graph()
graph = load_corridor()

# Or straight to the routing catalogue
network = load_network()

hazard = Hazard(rain_depth_mm=25.0)
result = cascade_engine.evaluate(graph, hazard)
print(result.service_loss, sorted(result.blocked_roads))

upgrade_ids = [u["id"] for u in load_upgrades()["upgrades"]]
hardened = cascade_engine.evaluate(graph, hazard, upgrades=upgrade_ids)
print(hardened.service_loss)  # lower once upgrades are in the set
```

`load_network()` adds `simulation-engine/` to `sys.path` lazily, so this package
can also be used on its own (inspection, plotting) without importing the engine.

## Costs

`cost_inr` in `upgrades.json` is a **`USER_ASSUMPTION`** — a team-selected
order-of-magnitude placeholder only. No source backs it. Replace with a sourced
figure before any real decision.

## Valley network

`valley/` holds the Koramangala-Challaghatta primary and secondary drain network with main roads, facilities and substations (7,535 nodes), split into three files:

```python
from geospatial import build_valley, loader
network = loader.load_network([build_valley.OUTPUT / name for name in build_valley.FILES])
```

It is for testing the engine at this size; the app does not offer it. See `docs/data-sources.md` for what is assumed.

```bash
python geospatial/time_valley.py      # timings
pip install -r geospatial/requirements-etl.txt
python geospatial/build_valley.py --osm southern-zone-latest.osm.pbf --drains DIR --retrieved YYYY-MM-DD
```

The rebuild reads a 536 MB extract and took under four minutes on one laptop.

## City store

`city/city.sqlite.gz` holds every primary and secondary drain in the city with main roads, facilities and substations. `city_store.py` reads one catchment at a time:

```python
from geospatial import city_store, loader
db = city_store.open_store()
payload = city_store.extract(db, "c001")   # loader.validate(payload)
```

To rebuild it and the map tiles, from the same downloads as the valley:

```bash
pip install -r geospatial/requirements-etl.txt
python geospatial/build_city.py --osm southern-zone-latest.osm.pbf --drains DIR --retrieved YYYY-MM-DD
python geospatial/build_tiles.py --drains DIR
```

`build_city.py` took a little over four minutes on one laptop. See `docs/data-sources.md` for what is assumed.

`area.py` cuts a dashboard-sized neighbourhood around one drain, with its 3D scene. The buildings it draws are rebuilt with:

```bash
python geospatial/build_shapes.py --osm southern-zone-latest.osm.pbf   # about 8 minutes
```

