"""A hand-built six-node demo network shared by the test suite.

Six functional nodes:

    D1  drainage, head of the chain, carries a pump fed by P1
    D2  drainage, mid chain, passes what D1 passed
    D3  drainage, outlet, discharges out of system
    P1  power substation feeding the pump at D1 and the clinic
    hospital  critical service (priority 10), powered by P1, road spur R4
    clinic    critical service (priority 8),  powered by P1, road spur R3

Layout (water flows D1 -> D2 -> D3; each road is linked to the drain above it)::

    entry -> R1 -- R2 -- R4 --> hospital
                    |
                    R3 --> clinic

    D1 -> R1,  D2 -> R2,  D3 -> R3 and R4

``base_graph`` is the healthy case: only the undersized head drain D1 spills,
and not enough of it to close R1, so no facility is cut off.
``graph_with_empty_roads`` trades drain storage for a blocked outlet, so D3
spills onto R3 and R4 and the cascade reaches a facility.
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

TOTAL_PRIORITY_WEIGHT = 18.0  # hospital 10 + clinic 8


def base_graph() -> nx.Graph:
    """Healthy network: no blocked road, no facility loss."""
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
    # each road is blocked when the overflow of the drain it is linked to
    # reaches config.ROAD_OVERFLOW_THRESHOLD_M3
    graph.add_node("R1", layer="road", drain="D1")
    graph.add_node("R2", layer="road", drain="D2")
    graph.add_node("R3", layer="road", drain="D3")
    graph.add_node("R4", layer="road", drain="D3")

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
    """Variant that floods the chain past the clinic spur, cutting the clinic off.

    Storage is removed from every drain and the outlet is throttled to nothing,
    which makes D3 spill the volume it received onto R3.  Two further
    assumptions shape this variant:

    * D1 is widened here so it conveys the whole storm, keeping R1 open and the
      hospital reachable;
    * the hospital spur R4 is re-linked to the mid-chain drain D2, which never
      spills, so only the clinic spur R3 closes.

    R3 then becomes impassable while R4 stays open, so the cascade cuts off the
    clinic alone.
    """
    graph = base_graph()
    for drain in ("D1", "D2", "D3"):
        graph.nodes[drain]["storage_m3"] = 0.0
    graph.nodes["D3"]["capacity_m3s"] = 0.0
    # assumed: widened head drain (180 m3 of capacity against 175 m3 of runoff)
    graph.nodes["D1"]["capacity_m3s"] = 0.050
    # assumed: hospital spur moved off the throttled outlet onto D2
    graph.nodes["R4"]["drain"] = "D2"
    if graph.has_edge("R4", "D3"):
        graph.remove_edge("R4", "D3")
    graph.add_edge("R4", "D2", link="drain")
    return graph


def graph_with_a_blocked_road() -> nx.Graph:
    """Variant where the storm is large enough to close the road over D1 too."""
    return graph_with_empty_roads()


def graph_with_power_failure() -> nx.Graph:
    """Variant whose only substation has zero capacity, so both facilities lose power."""
    graph = base_graph()
    graph.nodes["P1"]["capacity_mw"] = 0.0
    graph.nodes["P1"]["load_mw"] = 4.0
    return graph


# ---------------------------------------------------------------------------
# Heat fixtures
# ---------------------------------------------------------------------------

# assumed: ambient temperatures used to probe the heat rule.  These are test
# points chosen to sit either side of the config thresholds; they are not
# calibrated values (see the USER_ASSUMPTION block in src/config.py).  They are
# deliberately named differently from the config constants so a test can never
# mistake one for the other.
HEAT_COOL_C = 20.0
HEAT_WARM_C = 40.0
HEAT_HOT_C = 46.0

# P1 carries a 4.0 MW load against 8.0 MW of capacity, so it only fails once
# heat has halved its capacity: 8.0 * 0.5 == 4.0 MW at 40 degC.
P1_CAPACITY_MW = 8.0
P1_LOAD_MW = 4.0


def graph_with_heat_sensitive_power() -> nx.Graph:
    """Variant whose substation is marked heat-sensitive.

    Every other asset is left untouched, so any change in the result is caused
    by the heat rule classifying P1 and nothing else.
    """
    graph = base_graph()
    graph.nodes["P1"]["heat_sensitive"] = True
    return graph


def graph_with_heat_sensitive_facilities() -> nx.Graph:
    """Variant marking a road, a drain and a facility heat-sensitive.

    Used to show the heat rule classifies exactly the assets that opted in and
    leaves everything else -- notably the power layer -- alone.
    """
    graph = base_graph()
    graph.nodes["D2"]["heat_sensitive"] = True
    graph.nodes["R2"]["heat_sensitive"] = True
    graph.nodes["clinic"]["heat_sensitive"] = True
    return graph
