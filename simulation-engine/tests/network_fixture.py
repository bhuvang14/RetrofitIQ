"""A hand-built six-node demo network shared by the test suite.

Six functional nodes:

    D1  drainage, head of the chain, carries a pump fed by P1
    D2  drainage, mid chain, passes what D1 passed
    D3  drainage, outlet, discharges out of system
    P1  power substation feeding the pump at D1 and the clinic
    hospital  critical service (priority 10), powered by P1, road spur R4
    clinic    critical service (priority 8),  powered by P1, road spur R3

Layout (water flows D1 -> D2 -> D3; each drain floods the road above it)::

    entry -> R1 -- R2 -- R4 --> hospital
                    |
                    R3 --> clinic

    D1 -> R1,  D2 -> R2,  D3 -> R3 and R4

``base_graph`` is the healthy case: the clinic loses its road access
deterministically (R3 is flooded beyond the config threshold) while the
hospital stays reachable.  ``graph_with_empty_roads`` trades drain storage for a
fully blocked road network so the cascade reaches both facilities.
"""

import networkx as nx

from src import config

# assumed: test storm, 25 mm over one hour == 25 mm/h constant intensity
RAIN_DEPTH_MM = 25.0
INTENSITY_MM_H = 25.0

# assumed: drain chain capacities.  D1 is deliberately under-sized so the storm
# stresses and floods it; D2/D3 pass the 108 m3 that D1 forwards.
D1_CAPACITY_M3S = 0.020  # 72 m3 over the hour vs 175 m3 of runoff -> overflow
D1_STORAGE_M3 = 50.0
D1_AREA_HA = 1.0  # 0.7 * 25 mm * 1 ha * 10 = 175 m3

D2_CAPACITY_M3S = 5.0
D2_STORAGE_M3 = 0.0
D2_AREA_HA = 0.0

D3_CAPACITY_M3S = 5.0
D3_STORAGE_M3 = 0.0
D3_AREA_HA = 0.0

# assumed: 100 m of road, 5 m wide -> 500 m2 of flooded surface per road.  The
# pavement sits 0.30 m below the kerb, so anything that stands on it closes the
# road, and 0.05 m of spread water is already "stressed".
ROAD_LENGTH_M = 100.0
ROAD_WIDTH_M = 5.0
ROAD_AREA_M2 = ROAD_LENGTH_M * ROAD_WIDTH_M

# assumed: water standing on the pavement above this depth is "stressed"; the
# config threshold is what actually closes the road.
ROAD_WET_DEPTH_M = 0.05

TOTAL_PRIORITY_WEIGHT = 18.0  # hospital 10 + clinic 8


def base_graph() -> nx.Graph:
    """Healthy network: one stressed road, no blocked road, no facility loss."""
    graph = nx.Graph()

    # --- drainage layer -------------------------------------------------
    graph.add_node(
        "D1",
        layer="drainage",
        capacity_m3s=D1_CAPACITY_M3S,
        storage_m3=D1_STORAGE_M3,
        area_ha=D1_AREA_HA,
        downstream="D2",
        node_type="pump",
        power="P1",
    )
    graph.add_node(
        "D2",
        layer="drainage",
        capacity_m3s=D2_CAPACITY_M3S,
        storage_m3=D2_STORAGE_M3,
        area_ha=D2_AREA_HA,
        upstream="D1",
        downstream="D3",
    )
    graph.add_node(
        "D3",
        layer="drainage",
        capacity_m3s=D3_CAPACITY_M3S,
        storage_m3=D3_STORAGE_M3,
        area_ha=D3_AREA_HA,
        upstream="D2",
    )

    # --- power layer ----------------------------------------------------
    graph.add_node("P1", layer="power", capacity_mw=8.0, load_mw=4.0)

    # --- road layer -----------------------------------------------------
    # R1 sits under D1, so D1's overflow pools on it.  R3/R4 sit under the
    # outlet D3, and D3 would also carry whatever the mid-chain drain D2 spills
    # onto the same surface, so D2 is named as a second contributor.
    graph.add_node("R1", layer="road", length_m=ROAD_LENGTH_M, drain="D1")
    graph.add_node("R2", layer="road", length_m=ROAD_LENGTH_M, drain="D2")
    graph.add_node("R3", layer="road", length_m=ROAD_LENGTH_M, drain="D3", tertiary_drain=["D2"])
    graph.add_node("R4", layer="road", length_m=ROAD_LENGTH_M, drain="D3", tertiary_drain=["D2"])

    graph.add_edge("R1", "R2", kind="road", entry=True)
    graph.add_edge("R2", "R4", kind="road")
    graph.add_edge("R2", "R3", kind="road")
    graph.add_edge("R4", "hospital", kind="access")
    graph.add_edge("R3", "clinic", kind="access")

    # --- critical services ---------------------------------------------
    graph.add_node("hospital", layer="critical_service", service_type="hospital", priority_weight=10.0)
    graph.add_node("clinic", layer="critical_service", service_type="clinic", priority_weight=8.0)

    # --- cross-layer dependency edges ----------------------------------
    graph.add_edge("D1", "P1", link="power")
    graph.add_edge("clinic", "P1", link="power")
    graph.add_edge("hospital", "P1", link="power")
    graph.add_edge("R1", "D1", link="drain")
    graph.add_edge("R2", "D2", link="drain")
    graph.add_edge("R3", "D3", link="drain")
    graph.add_edge("R4", "D3", link="drain")

    return graph


def graph_with_empty_roads() -> nx.Graph:
    """Variant that floods the whole chain, so the cascade reaches a facility.

    Storage is removed from every drain and the outlet is throttled to nothing,
    which makes D3 spill the volume it received.  R3 and R4 sit under D3, so
    both the clinic spur and the hospital spur become impassable.
    """
    graph = base_graph()
    for drain in ("D1", "D2", "D3"):
        graph.nodes[drain]["storage_m3"] = 0.0
    graph.nodes["D3"]["capacity_m3s"] = 0.0
    return graph


def graph_with_a_blocked_road() -> nx.Graph:
    """Variant where stored water all spills at once, closing the road over D1."""
    graph = graph_with_empty_roads()
    for road in ("R1", "R3", "R4"):
        graph.nodes[road]["area_m2"] = 150.0  # a narrow surface pools deep
    return graph


def graph_with_power_failure() -> nx.Graph:
    """Variant whose only substation has zero capacity, so both facilities lose power."""
    graph = base_graph()
    graph.nodes["P1"]["capacity_mw"] = 0.0
    graph.nodes["P1"]["load_mw"] = 4.0
    return graph
