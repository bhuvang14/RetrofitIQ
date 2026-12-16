"""Heat hazard tests: ambient temperature -> derated capacity -> cascade.

The heat rule is the rainfall rule's sibling: deterministic, configurable, and
built from USER_ASSUMPTION thresholds that are explicitly *not* calibrated.
These tests pin down the classification boundaries, the capacity derating, and
the propagation of a heat-stressed substation through the existing cascade.
"""

from __future__ import annotations

import copy
import json

import networkx as nx
import pytest

from src import cascade_engine, config, hazard_model, heat_model
from src.cascade_engine import evaluate_heat
from src.heat_model import Heat, heat_capacity_factor, heat_state
from src.hazard_model import STATE_FAILED, STATE_NORMAL, STATE_STRESSED

from tests.network_fixture import (
    HEAT_COOL_C,
    HEAT_HOT_C,
    HEAT_WARM_C,
    P1_CAPACITY_MW,
    P1_LOAD_MW,
    TOTAL_PRIORITY_WEIGHT,
    base_graph,
    graph_with_heat_sensitive_facilities,
    graph_with_heat_sensitive_power,
)

# assumed: the midpoint of the stress ramp.  With the default anchors the ramp
# runs from 1.0 at 35 degC to HEAT_STRESS_CAPACITY_FACTOR (0.80) at 45 degC, so
# 42.5 degC leaves 0.85 of nominal and P1 still carries its 4.0 MW load against
# 8.0 * 0.85 == 6.80 MW.  Utilisation only reaches 1.0 at the failure
# temperature itself, where the capacity collapses to HEAT_FAILURE_CAPACITY_FACTOR.
P1_RAMP_MIDPOINT_TEMPERATURE_C = 42.5


# ---------------------------------------------------------------------------
# 1. Normal conditions
# ---------------------------------------------------------------------------


def test_cool_temperature_leaves_everything_normal():
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_COOL_C))

    assert result.heat_states == {"P1": STATE_NORMAL}
    assert result.power_states["P1"] == STATE_NORMAL
    assert result.derated_capacity == {}
    assert result.failed_power_nodes == set()
    assert result.stopped_pumps == set()
    assert result.lost_facilities == set()
    assert result.service_loss == 0.0


def test_heat_alone_without_any_marked_asset_changes_nothing():
    """A network that never opted in is unaffected, however hot it gets."""
    result = evaluate_heat(base_graph(), Heat(temperature_c=HEAT_HOT_C + 20.0))

    assert result.heat_states == {}
    assert result.derated_capacity == {}
    assert result.power_states["P1"] == STATE_NORMAL
    assert result.service_loss == 0.0


# ---------------------------------------------------------------------------
# 2. Crossing the stress threshold
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "temperature, expected",
    [
        (HEAT_COOL_C, STATE_NORMAL),
        (config.HEAT_STRESS_TEMPERATURE_C - 0.1, STATE_NORMAL),
        (config.HEAT_STRESS_TEMPERATURE_C, STATE_STRESSED),
        (HEAT_WARM_C, STATE_STRESSED),
    ],
)
def test_stress_threshold_classification(temperature, expected):
    assert heat_state(temperature) == expected


def test_crossing_the_stress_threshold_marks_the_asset_stressed():
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_WARM_C))

    assert result.heat_states == {"P1": STATE_STRESSED}
    # 40 degC leaves 8.0 * 0.90 == 7.20 MW against a 4.0 MW load, so the asset is
    # heat-stressed but the power layer still carries its load
    assert heat_capacity_factor(HEAT_WARM_C) == pytest.approx(0.90)
    assert result.derated_capacity["P1"] == pytest.approx(P1_CAPACITY_MW * 0.90)
    assert result.power_states["P1"] == STATE_NORMAL
    assert result.service_loss == 0.0


# ---------------------------------------------------------------------------
# 3. Crossing the failure threshold
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "temperature, expected",
    [
        (config.HEAT_FAILURE_TEMPERATURE_C - 0.1, STATE_STRESSED),
        (config.HEAT_FAILURE_TEMPERATURE_C, STATE_FAILED),
        (HEAT_HOT_C, STATE_FAILED),
    ],
)
def test_failure_threshold_classification(temperature, expected):
    assert heat_state(temperature) == expected


def test_crossing_the_failure_threshold_fails_the_asset_and_its_dependents():
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_HOT_C))

    assert result.heat_states == {"P1": STATE_FAILED}
    assert result.power_states["P1"] == STATE_FAILED
    assert result.failed_power_nodes == {"P1"}
    assert result.stopped_pumps == {"D1"}
    assert result.lost_facilities == {"hospital", "clinic"}
    assert result.service_loss == pytest.approx(TOTAL_PRIORITY_WEIGHT)


# ---------------------------------------------------------------------------
# 4. Capacity reduction under heat stress
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "temperature, expected_factor",
    [
        (HEAT_COOL_C, 1.0),
        (config.HEAT_STRESS_TEMPERATURE_C, 1.0),
        (40.0, 0.90),  # 40 degC is halfway up the 35..45 degC ramp
        (config.HEAT_FAILURE_TEMPERATURE_C - 1e-6, config.HEAT_STRESS_CAPACITY_FACTOR),
        (config.HEAT_FAILURE_TEMPERATURE_C, config.HEAT_FAILURE_CAPACITY_FACTOR),
        (HEAT_HOT_C, config.HEAT_FAILURE_CAPACITY_FACTOR),
    ],
)
def test_capacity_factor_is_monotonic_and_hits_the_configured_bounds(temperature, expected_factor):
    assert heat_capacity_factor(temperature) == pytest.approx(expected_factor)


def test_stress_ramp_is_anchored_on_the_stress_factor_not_the_failure_factor():
    """The ramp ends on HEAT_STRESS_CAPACITY_FACTOR; the failure factor is a step.

    This is the regression guard for the original defect: the interpolation ran
    from 1.0 all the way to HEAT_FAILURE_CAPACITY_FACTOR, which left
    HEAT_STRESS_CAPACITY_FACTOR read but unused and made the curve disagree with
    its own docstring and with the config comment.
    """
    just_below = heat_capacity_factor(config.HEAT_FAILURE_TEMPERATURE_C - 1e-6)

    assert just_below == pytest.approx(config.HEAT_STRESS_CAPACITY_FACTOR)
    assert just_below != pytest.approx(config.HEAT_FAILURE_CAPACITY_FACTOR)
    # the two factors are genuinely different anchors, so both must be visible
    assert config.HEAT_FAILURE_CAPACITY_FACTOR < config.HEAT_STRESS_CAPACITY_FACTOR


@pytest.mark.parametrize("stress_factor", [0.0, 0.5, 0.80, 0.99])
def test_stress_capacity_factor_actually_drives_the_ramp(stress_factor, monkeypatch):
    """Changing the configured stress factor must change the derating."""
    monkeypatch.setattr(config, "HEAT_STRESS_CAPACITY_FACTOR", stress_factor)

    # midpoint of the ramp: halfway between 1.0 and the configured stress factor
    midpoint = (config.HEAT_STRESS_TEMPERATURE_C + config.HEAT_FAILURE_TEMPERATURE_C) / 2
    assert heat_capacity_factor(midpoint) == pytest.approx(1.0 + 0.5 * (stress_factor - 1.0))
    # just below the failure temperature the ramp has landed on the stress factor
    assert heat_capacity_factor(config.HEAT_FAILURE_TEMPERATURE_C - 1e-6) == pytest.approx(
        stress_factor, abs=1e-6
    )


def test_capacity_factor_never_increases_with_temperature():
    temperatures = [20.0, 34.0, 35.0, 36.0, 40.0, 44.0, 45.0, 60.0]
    factors = [heat_capacity_factor(t) for t in temperatures]
    assert all(later <= earlier for earlier, later in zip(factors, factors[1:]))
    assert all(0.0 <= factor <= 1.0 for factor in factors)


def test_capacity_is_reduced_by_the_derating_factor():
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=37.0))

    # 37 degC: progress = (37-35)/10 = 0.2 -> factor = 1 + 0.2*(0.8-1) = 0.96
    assert heat_capacity_factor(37.0) == pytest.approx(0.96)
    assert result.derated_capacity["P1"] == pytest.approx(P1_CAPACITY_MW * 0.96)
    asset = result.steps[cascade_engine.T1_DIRECT_STRESS]["derated_capacity"]
    assert asset["P1"] == pytest.approx(P1_CAPACITY_MW * 0.96)


def test_derated_capacity_is_reported_in_the_heat_result():
    heat_result = heat_model.evaluate_heat(
        graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_WARM_C)
    )
    p1 = heat_result.assets["P1"]

    assert p1.nominal_capacity == pytest.approx(P1_CAPACITY_MW)
    # 40 degC -> factor 0.90 -> 7.2 MW available against a 4.0 MW load
    assert p1.capacity_factor == pytest.approx(0.90)
    assert p1.available_capacity == pytest.approx(P1_CAPACITY_MW * 0.90)
    assert p1.temperature_c == HEAT_WARM_C
    assert heat_result.derated["P1"] == pytest.approx(P1_CAPACITY_MW * 0.90)


def test_an_upgrade_restores_nominal_capacity_and_prevents_the_cascade():
    graph = graph_with_heat_sensitive_power()
    graph.nodes["P1"]["upgrade"] = "heat_harden_p1"

    unprotected = evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))
    protected = evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C), upgrades={"heat_harden_p1"})

    assert unprotected.service_loss == pytest.approx(TOTAL_PRIORITY_WEIGHT)
    assert protected.heat_states == {"P1": STATE_NORMAL}
    assert protected.derated_capacity == {}
    assert protected.power_states["P1"] == STATE_NORMAL
    assert protected.lost_facilities == set()
    assert protected.service_loss == 0.0


# ---------------------------------------------------------------------------
# 5. Downstream cascade propagation
# ---------------------------------------------------------------------------


def test_heat_propagates_through_power_to_pumps_and_facilities():
    """The full chain: hot substation -> derated -> failed -> pump stops -> services lost."""
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_HOT_C))

    # 1. heat classifies the substation
    assert result.heat_states["P1"] == STATE_FAILED
    # 2. the reduced capacity makes the substation fail at the power layer
    assert result.power_states["P1"] == STATE_FAILED
    # 3. the pump it feeds stops
    assert result.stopped_pumps == {"D1"}
    # 4. both facilities depend on that substation and are lost
    assert result.unpowered_facilities == {"hospital", "clinic"}
    assert result.facility_states["hospital"] == STATE_FAILED
    assert result.facility_states["clinic"] == STATE_FAILED
    assert result.lost_priority_weight == {"clinic": 8.0, "hospital": 10.0}
    assert result.service_loss == pytest.approx(TOTAL_PRIORITY_WEIGHT)


def test_heat_impact_is_monotonic_in_temperature():
    """Hotter never means less loss on this network."""
    losses = [
        evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=t)).service_loss
        for t in (10.0, 30.0, 39.0, P1_RAMP_MIDPOINT_TEMPERATURE_C, 45.0, 55.0)
    ]
    assert losses == sorted(losses)
    assert losses[0] == 0.0
    assert losses[-1] == pytest.approx(TOTAL_PRIORITY_WEIGHT)


def test_heat_plus_rain_combines_both_hazards():
    """A heat event and a storm can be evaluated together without interference."""
    graph = graph_with_heat_sensitive_power()
    heat_only = evaluate_heat(graph, Heat(temperature_c=HEAT_COOL_C), rain_depth_mm=0.0)
    combined = evaluate_heat(graph, Heat(temperature_c=HEAT_COOL_C), rain_depth_mm=25.0)

    # the cool substation behaves normally either way ...
    assert combined.heat_states == {"P1": STATE_NORMAL}
    assert heat_only.power_states["P1"] == STATE_NORMAL
    assert combined.power_states["P1"] == STATE_NORMAL
    # ... and rain still routes, so the rainfall path is untouched by heat
    assert combined.drain_states["D1"] == STATE_FAILED
    assert combined.drain_overflow_m3["D1"] > 0.0


# ---------------------------------------------------------------------------
# 6. Unaffected infrastructure
# ---------------------------------------------------------------------------


def test_only_marked_assets_are_classified_by_heat():
    result = evaluate_heat(graph_with_heat_sensitive_facilities(), Heat(temperature_c=HEAT_HOT_C + 20.0))

    assert result.heat_states == {"D2": STATE_FAILED, "R2": STATE_FAILED, "clinic": STATE_FAILED}
    # the power layer never opted in, so it is untouched by the heat rule
    assert result.power_states["P1"] == STATE_NORMAL
    assert result.failed_power_nodes == set()
    assert "P1" not in result.derated_capacity


def test_roads_are_not_blocked_by_heat_alone():
    """Heat is not a flood: it blocks no road and cuts off no facility by reachability."""
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_HOT_C))

    assert result.blocked_roads == set()
    assert result.reachable_nodes == {"R1", "R2", "R3", "R4", "hospital", "clinic"}
    assert result.unreachable_facilities == set()


def test_an_asset_can_override_its_own_exposure():
    """A shaded asset can stay cool while the ambient temperature is extreme."""
    graph = graph_with_heat_sensitive_power()
    graph.nodes["P1"][config.HEAT_EXPOSURE_ATTRIBUTE] = HEAT_COOL_C

    result = evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))

    assert result.heat_states == {"P1": STATE_NORMAL}
    assert result.service_loss == 0.0


# ---------------------------------------------------------------------------
# 7. Boundary conditions
# ---------------------------------------------------------------------------


def test_thresholds_are_inclusive_at_both_bounds():
    assert heat_state(config.HEAT_STRESS_TEMPERATURE_C) == STATE_STRESSED
    assert heat_state(config.HEAT_FAILURE_TEMPERATURE_C) == STATE_FAILED
    # a hair below each bound stays in the lower band
    assert heat_state(config.HEAT_STRESS_TEMPERATURE_C - 1e-6) == STATE_NORMAL
    assert heat_state(config.HEAT_FAILURE_TEMPERATURE_C - 1e-6) == STATE_STRESSED


def test_failure_boundary_sits_exactly_where_the_load_is_reached():
    """Utilisation reaches 1.0 only at the failure temperature, so failure flips there.

    The ramp no longer reaches the load at 40 degC: it still leaves 7.20 MW of
    the 8.0 MW nominal capacity, so P1 stays up until the failure step at 45 degC
    collapses its capacity to HEAT_FAILURE_CAPACITY_FACTOR.
    """
    just_below = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=44.9))
    at_boundary = evaluate_heat(
        graph_with_heat_sensitive_power(), Heat(temperature_c=config.HEAT_FAILURE_TEMPERATURE_C)
    )

    assert just_below.heat_states["P1"] == STATE_STRESSED
    assert just_below.service_loss == 0.0
    assert heat_capacity_factor(44.9) == pytest.approx(0.802)
    assert just_below.power_states["P1"] == STATE_NORMAL
    assert at_boundary.heat_states["P1"] == STATE_FAILED
    assert at_boundary.service_loss == pytest.approx(TOTAL_PRIORITY_WEIGHT)


def test_the_ramp_midpoint_does_not_by_itself_fail_the_substation():
    """Partial derating is not failure: the load is what decides."""
    midpoint = evaluate_heat(
        graph_with_heat_sensitive_power(), Heat(temperature_c=P1_RAMP_MIDPOINT_TEMPERATURE_C)
    )

    assert midpoint.heat_states["P1"] == STATE_STRESSED
    # the midpoint of the ramp leaves 0.85 of the 8.0 MW nominal, well above load
    assert midpoint.derated_capacity["P1"] == pytest.approx(P1_CAPACITY_MW * 0.85)
    assert midpoint.derated_capacity["P1"] > P1_LOAD_MW
    assert midpoint.power_states["P1"] == STATE_NORMAL
    assert midpoint.service_loss == 0.0


def test_extreme_temperatures_do_not_exceed_the_capacity_bounds():
    for temperature in (-50.0, 0.0, 100.0, 1000.0):
        factor = heat_capacity_factor(temperature)
        assert 0.0 <= factor <= 1.0
    assert heat_capacity_factor(-50.0) == 1.0
    assert heat_capacity_factor(1000.0) == config.HEAT_FAILURE_CAPACITY_FACTOR


# ---------------------------------------------------------------------------
# 8. Invalid or missing temperature inputs
# ---------------------------------------------------------------------------


def test_missing_temperature_is_rejected():
    with pytest.raises(ValueError):
        Heat(temperature_c=None)


def test_non_numeric_temperature_is_rejected():
    for bad in ("hot", [30.0], {"t": 30.0}, True):
        with pytest.raises(TypeError):
            Heat(temperature_c=bad)


def test_nan_temperature_is_rejected():
    with pytest.raises(ValueError):
        Heat(temperature_c=float("nan"))


@pytest.mark.parametrize("bad", [float("inf"), float("-inf")])
def test_infinite_temperature_is_rejected(bad):
    """NaN was rejected but both infinities slipped through.

    Both are nonsense as a reading from a thermometer: +inf silently failed
    every asset in the network and -inf silently reported a heatwave as cool.
    """
    with pytest.raises(ValueError):
        Heat(temperature_c=bad)


def test_very_large_but_finite_temperatures_are_still_accepted():
    """Only non-finite values are rejected; the finite range stays open."""
    assert Heat(temperature_c=1e6).temperature_c == 1e6
    assert Heat(temperature_c=-1e6).temperature_c == -1e6
    assert heat_capacity_factor(1e6) == config.HEAT_FAILURE_CAPACITY_FACTOR


def test_evaluate_heat_rejects_a_non_heat_hazard():
    with pytest.raises(TypeError):
        evaluate_heat(graph_with_heat_sensitive_power(), 40.0)


@pytest.mark.parametrize("bad", ["not-a-graph", [1, 2, 3], {"a": 1}, 5, 3.5, object()])
def test_evaluate_heat_rejects_a_bad_network(bad):
    with pytest.raises(TypeError):
        evaluate_heat(bad, Heat(temperature_c=HEAT_WARM_C))


def test_an_empty_but_real_graph_is_still_a_valid_network():
    """Validation rejects non-graphs, not empty graphs."""
    result = heat_model.evaluate_heat(nx.Graph(), Heat(temperature_c=HEAT_WARM_C))

    assert result.asset_states == {}
    assert result.derated == {}


def test_none_graph_is_an_explicit_empty_result():
    """``None`` stays the documented "no graph" case rather than an error."""
    result = heat_model.evaluate_heat(None, Heat(temperature_c=HEAT_WARM_C))

    assert result.asset_states == {}
    assert result.heat["temperature_c"] == HEAT_WARM_C


# ---------------------------------------------------------------------------
# 9. The heat-sensitive marker is a boolean, not a truthy value
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("value", [True, "true", "TRUE", " true ", "1", "yes", "on", 1])
def test_only_a_true_marker_enables_the_heat_rule(value):
    assert heat_model.is_heat_sensitive({config.HEAT_SENSITIVE_ATTRIBUTE: value}) is True


@pytest.mark.parametrize(
    "value",
    [False, None, "false", "False", "FALSE", " false ", "0", "no", "off", "", 0, 0.0],
)
def test_a_falsey_marker_never_enables_the_heat_rule(value):
    assert heat_model.is_heat_sensitive({config.HEAT_SENSITIVE_ATTRIBUTE: value}) is False


@pytest.mark.parametrize("value", ["false", "False", "no", "0", [], [0], float("nan"), 2, -1, "maybe"])
def test_the_string_false_does_not_switch_on_a_heat_sensitive_asset(value):
    """The original defect: bool("false") is True, so a serialised flag turned heat on."""
    graph = graph_with_heat_sensitive_power()
    graph.nodes["P1"][config.HEAT_SENSITIVE_ATTRIBUTE] = value

    result = evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))

    assert result.heat_states == {}
    assert result.power_states["P1"] == STATE_NORMAL
    assert result.service_loss == 0.0


@pytest.mark.parametrize("value", ["maybe", [1], {"on": True}, object()])
def test_an_unreadable_marker_is_not_treated_as_an_opt_in(value):
    """An ambiguous marker must not fail the whole run for unrelated assets."""
    graph = graph_with_heat_sensitive_power()
    graph.nodes["P1"][config.HEAT_SENSITIVE_ATTRIBUTE] = value

    assert heat_model.is_heat_sensitive(graph.nodes["P1"]) is False
    result = evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))
    assert result.heat_states == {}
    assert result.service_loss == 0.0


def test_a_missing_marker_is_not_heat_sensitive():
    assert heat_model.is_heat_sensitive({}) is False


def test_a_true_marker_is_still_recognised_end_to_end():
    """The opt-in path is unchanged for the documented boolean form."""
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_HOT_C))

    assert result.heat_states == {"P1": STATE_FAILED}
    assert result.service_loss == pytest.approx(TOTAL_PRIORITY_WEIGHT)


# ---------------------------------------------------------------------------
# 10. Asset-specific exposure validation
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_exposure_is_rejected(bad):
    """A NaN exposure used to read as "cool", hiding the hazard entirely."""
    graph = graph_with_heat_sensitive_power()
    graph.nodes["P1"][config.HEAT_EXPOSURE_ATTRIBUTE] = bad

    with pytest.raises(ValueError):
        evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))


@pytest.mark.parametrize("bad", ["hot", [30.0], {"t": 30.0}, True])
def test_non_numeric_exposure_is_rejected(bad):
    graph = graph_with_heat_sensitive_power()
    graph.nodes["P1"][config.HEAT_EXPOSURE_ATTRIBUTE] = bad

    with pytest.raises(TypeError):
        evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))


def test_a_valid_exposure_still_overrides_the_ambient_temperature():
    graph = graph_with_heat_sensitive_power()
    graph.nodes["P1"][config.HEAT_EXPOSURE_ATTRIBUTE] = 37.0

    result = evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))

    assert result.heat_states == {"P1": STATE_STRESSED}
    assert result.derated_capacity["P1"] == pytest.approx(P1_CAPACITY_MW * 0.96)


def test_an_unreadable_exposure_on_an_unmarked_node_is_ignored():
    """Only opted-in assets are asked for their exposure, so strays do not raise."""
    graph = graph_with_heat_sensitive_power()
    graph.nodes["D1"][config.HEAT_EXPOSURE_ATTRIBUTE] = "hot"  # D1 never opted in

    result = evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))

    assert result.heat_states == {"P1": STATE_FAILED}
    assert result.service_loss == pytest.approx(TOTAL_PRIORITY_WEIGHT)


def test_asset_temperature_defaults_to_the_ambient_value():
    assert heat_model.asset_temperature_c({"heat_sensitive": True}, HEAT_WARM_C) == HEAT_WARM_C
    assert heat_model.asset_temperature_c({"heat_exposure_c": 30}, HEAT_WARM_C) == 30.0


# ---------------------------------------------------------------------------
# Determinism and purity (matching the existing project conventions)
# ---------------------------------------------------------------------------


def test_heat_evaluation_is_repeatable():
    graph = graph_with_heat_sensitive_power()

    def fingerprint(result) -> str:
        return json.dumps(result.as_dict(), sort_keys=True, default=str)

    first = fingerprint(evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C)))
    second = fingerprint(evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C)))
    assert first == second


def test_heat_evaluation_does_not_mutate_the_graph_or_the_hazard():
    graph = graph_with_heat_sensitive_power()
    before_nodes = {n: copy.deepcopy(d) for n, d in graph.nodes(data=True)}
    before_edges = {(u, v): copy.deepcopy(d) for u, v, d in graph.edges(data=True)}
    heat = Heat(temperature_c=HEAT_HOT_C)
    snapshot = copy.deepcopy(heat.__dict__)

    evaluate_heat(graph, heat)

    for node, data in graph.nodes(data=True):
        assert data == before_nodes[node], f"node {node} was modified"
    for u, v, data in graph.edges(data=True):
        assert data == before_edges[(u, v)], f"edge {(u, v)} was modified"
    assert heat.__dict__ == snapshot


def test_heat_thresholds_are_the_documented_user_assumptions():
    assert config.HEAT_STRESS_TEMPERATURE_C == 35.0
    assert config.HEAT_FAILURE_TEMPERATURE_C == 45.0
    assert config.HEAT_STRESS_CAPACITY_FACTOR == 0.80
    assert config.HEAT_FAILURE_CAPACITY_FACTOR == 0.00
    assert config.HEAT_STRESS_TEMPERATURE_C < config.HEAT_FAILURE_TEMPERATURE_C
    assert config.HEAT_FAILURE_CAPACITY_FACTOR <= config.HEAT_STRESS_CAPACITY_FACTOR


def test_heat_module_exposes_only_deterministic_helpers():
    payload = json.dumps(
        heat_model.evaluate_heat(
            graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_HOT_C)
        ).as_dict(),
        default=str,
    ).lower()
    for banned in ("probability", "probabilistic", "random", "likelihood", "chance"):
        assert banned not in payload


# ---------------------------------------------------------------------------
# 11. H1: state and capacity factor share one threshold tolerance
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "temperature",
    [
        config.HEAT_STRESS_TEMPERATURE_C - 1e-8,
        config.HEAT_STRESS_TEMPERATURE_C - 1e-9,
        config.HEAT_STRESS_TEMPERATURE_C,
        config.HEAT_STRESS_TEMPERATURE_C + 1e-9,
        config.HEAT_FAILURE_TEMPERATURE_C - 1e-8,
        config.HEAT_FAILURE_TEMPERATURE_C - 1e-9,
        config.HEAT_FAILURE_TEMPERATURE_C,
        config.HEAT_FAILURE_TEMPERATURE_C + 1e-9,
    ],
)
def test_state_and_capacity_factor_never_contradict_each_other(temperature):
    """The two rules must agree about the same reading.

    The original defect: ``heat_state`` applied ``_EPS`` to both bounds while
    ``heat_capacity_factor`` applied it only to the failure bound, so a hair
    below the failure temperature an asset was reported ``stressed`` (still
    operating) while already carrying exactly zero capacity.
    """
    state = heat_state(temperature)
    factor = heat_capacity_factor(temperature)

    assert 0.0 <= factor <= 1.0
    if state == STATE_FAILED:
        assert factor == pytest.approx(config.HEAT_FAILURE_CAPACITY_FACTOR)
    if state == STATE_NORMAL:
        assert factor == pytest.approx(1.0)


def test_the_eps_band_below_the_failure_temperature_is_consistent():
    """Regression pin for the exact window that used to contradict itself."""
    just_below = config.HEAT_FAILURE_TEMPERATURE_C - 1e-9

    assert heat_state(just_below) == STATE_FAILED
    assert heat_capacity_factor(just_below) == pytest.approx(config.HEAT_FAILURE_CAPACITY_FACTOR)


def test_the_eps_band_below_the_stress_temperature_is_consistent():
    just_below = config.HEAT_STRESS_TEMPERATURE_C - 1e-9

    assert heat_state(just_below) == STATE_STRESSED
    assert heat_capacity_factor(just_below) == pytest.approx(1.0)


def test_effective_temperature_snaps_onto_a_threshold():
    snap = heat_model._effective_temperature

    assert snap(config.HEAT_STRESS_TEMPERATURE_C - 1e-10) == config.HEAT_STRESS_TEMPERATURE_C
    assert snap(config.HEAT_FAILURE_TEMPERATURE_C + 1e-10) == config.HEAT_FAILURE_TEMPERATURE_C
    # well away from a threshold the reading is returned untouched
    assert snap(40.0) == 40.0
    with pytest.raises(ValueError):
        snap(float("nan"))


def test_reported_state_matches_the_capacity_step_it_took():
    """An asset reported ``failed`` must carry no capacity in the same result."""
    for temperature in (HEAT_HOT_C, config.HEAT_FAILURE_TEMPERATURE_C - 1e-9):
        result = heat_model.evaluate_heat(
            graph_with_heat_sensitive_power(), Heat(temperature_c=temperature)
        )
        asset = result.assets["P1"]

        assert asset.state == heat_state(temperature)
        if asset.state == STATE_FAILED:
            assert asset.capacity_factor == pytest.approx(config.HEAT_FAILURE_CAPACITY_FACTOR)


# ---------------------------------------------------------------------------
# 12. H2: capacities and dimensionless factors never share a field
# ---------------------------------------------------------------------------


def test_derated_capacity_carries_only_actual_capacities():
    result = heat_model.evaluate_heat(
        graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_WARM_C)
    )

    assert result.derated == {"P1": pytest.approx(P1_CAPACITY_MW * 0.90)}
    assert result.derated_fraction == {"P1": pytest.approx(0.10)}


def test_an_asset_without_a_nominal_capacity_never_reports_a_bare_factor():
    """The original defect: ``derated`` fell back to the dimensionless factor.

    An asset with no parseable nominal capacity used to put ``0.9`` into a dict
    whose other values are MW, so a consumer could not tell "0.9 MW" from
    "90% derated".  The capacity dict is now empty for such an asset and only
    the clearly dimensionless field carries a number.
    """
    graph = nx.Graph()
    graph.add_node("P1", layer="power", load_mw=4.0, heat_sensitive=True)  # no capacity at all

    result = heat_model.evaluate_heat(graph, Heat(temperature_c=HEAT_WARM_C))

    asset = result.assets["P1"]
    assert asset.nominal_capacity is None
    assert asset.available_capacity is None
    assert result.derated == {}
    assert result.derated_fraction == {"P1": pytest.approx(0.10)}


def test_a_drain_without_a_capacity_attribute_reports_no_capacity():
    graph = nx.Graph()
    graph.add_node("D9", layer="drainage", heat_sensitive=True)

    result = heat_model.evaluate_heat(graph, Heat(temperature_c=HEAT_WARM_C))

    assert result.derated == {}
    assert result.derated_fraction == {"D9": pytest.approx(0.10)}


def test_derated_fraction_is_dimensionless_for_every_derated_asset():
    for temperature in (36.0, 40.0, 44.0):
        result = heat_model.evaluate_heat(
            graph_with_heat_sensitive_power(), Heat(temperature_c=temperature)
        )
        for name, fraction in result.derated_fraction.items():
            assert 0.0 <= fraction <= 1.0
            assert fraction == pytest.approx(1.0 - result.assets[name].capacity_factor)


def test_cascade_exposes_the_unit_separated_fields():
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_WARM_C))

    assert result.derated_capacity == {"P1": pytest.approx(P1_CAPACITY_MW * 0.90)}
    assert result.derated_fraction == {"P1": pytest.approx(0.10)}
    step = result.steps[cascade_engine.T1_DIRECT_STRESS]
    assert step["derated_capacity"] == {"P1": pytest.approx(P1_CAPACITY_MW * 0.90)}
    assert step["derated_fraction"] == {"P1": pytest.approx(0.10)}
    assert result.as_dict()["derated_fraction"] == {"P1": pytest.approx(0.10)}


def test_an_undamaged_run_reports_no_derating_in_either_field():
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_COOL_C))

    assert result.derated_capacity == {}
    assert result.derated_fraction == {}


# ---------------------------------------------------------------------------
# 13. H7: malformed nominal capacity is rejected, never silently dropped
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("bad", ["8", "x", [8.0], {"mw": 8.0}, True])
def test_a_non_numeric_capacity_is_rejected(bad):
    """A typo used to degrade silently to "no capacity"."""
    graph = nx.Graph()
    graph.add_node("P1", layer="power", capacity_mw=bad, heat_sensitive=True)

    with pytest.raises(TypeError):
        heat_model.evaluate_heat(graph, Heat(temperature_c=HEAT_WARM_C))


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_a_non_finite_capacity_is_rejected(bad):
    """NaN used to propagate into available_capacity and on into the cascade."""
    graph = nx.Graph()
    graph.add_node("P1", layer="power", capacity_mw=bad, heat_sensitive=True)

    with pytest.raises(ValueError):
        heat_model.evaluate_heat(graph, Heat(temperature_c=HEAT_WARM_C))


def test_a_negative_capacity_is_rejected():
    graph = nx.Graph()
    graph.add_node("P1", layer="power", capacity_mw=-8.0, heat_sensitive=True)

    with pytest.raises(ValueError):
        heat_model.evaluate_heat(graph, Heat(temperature_c=HEAT_WARM_C))


def test_the_capacity_fallback_keys_are_validated_too():
    for key in ("capacity", "capacity_m3s"):
        graph = nx.Graph()
        graph.add_node("X", layer="drainage", heat_sensitive=True, **{key: "nonsense"})
        with pytest.raises(TypeError):
            heat_model.evaluate_heat(graph, Heat(temperature_c=HEAT_WARM_C))


def test_a_simply_absent_capacity_stays_legal():
    """Missing is a legitimate "nothing to derate", unlike malformed."""
    graph = nx.Graph()
    graph.add_node("X", layer="drainage", heat_sensitive=True)

    result = heat_model.evaluate_heat(graph, Heat(temperature_c=HEAT_WARM_C))

    assert result.assets["X"].nominal_capacity is None
    assert result.assets["X"].capacity_factor == pytest.approx(0.90)


def test_zero_capacity_is_accepted_and_stays_zero():
    graph = nx.Graph()
    graph.add_node("P1", layer="power", capacity_mw=0.0, load_mw=4.0, heat_sensitive=True)

    result = heat_model.evaluate_heat(graph, Heat(temperature_c=HEAT_WARM_C))

    assert result.assets["P1"].nominal_capacity == 0.0
    assert result.assets["P1"].available_capacity == 0.0


def test_a_malformed_capacity_on_an_unmarked_asset_is_never_read():
    """Only heat-sensitive assets are derated, so strays elsewhere are ignored."""
    graph = graph_with_heat_sensitive_power()
    graph.nodes["D1"]["capacity_m3s"] = "nonsense"  # D1 never opted in

    result = heat_model.evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))

    assert result.asset_states == {"P1": STATE_FAILED}


# ---------------------------------------------------------------------------
# 14. H3: scenario metadata describes everything that was simulated
# ---------------------------------------------------------------------------


def test_heat_only_metadata_reports_a_zero_rainfall():
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_HOT_C))

    assert result.hazard["temperature_c"] == HEAT_HOT_C
    assert result.hazard["rain_depth_mm"] == 0.0


def test_combined_metadata_preserves_the_rainfall_depth():
    """The original defect: a combined run advertised itself as heat-only."""
    result = evaluate_heat(
        graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_HOT_C), rain_depth_mm=25.0
    )

    assert result.hazard["rain_depth_mm"] == 25.0
    assert result.hazard["temperature_c"] == HEAT_HOT_C
    # the rain really did run, so the metadata now agrees with the result
    assert result.drain_states["D1"] == STATE_FAILED
    assert result.blocked_roads == {"R1"}


def test_heat_metadata_keeps_its_documented_threshold_keys():
    result = evaluate_heat(graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_WARM_C))

    assert result.hazard["stress_temperature_c"] == config.HEAT_STRESS_TEMPERATURE_C
    assert result.hazard["failure_temperature_c"] == config.HEAT_FAILURE_TEMPERATURE_C


def test_rain_metadata_on_the_rainfall_path_is_untouched():
    """The rainfall entry point keeps its own hazard shape."""
    rain_only = cascade_engine.evaluate(
        graph_with_heat_sensitive_power(), hazard_model.Hazard(rain_depth_mm=25.0)
    )

    assert rain_only.hazard["rain_depth_mm"] == 25.0
    assert "temperature_c" not in rain_only.hazard


# ---------------------------------------------------------------------------
# 15. H5: rainfall depth is validated
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_a_non_finite_rainfall_depth_is_rejected(bad):
    """NaN used to pass silently: no runoff, and a clean-looking catchment."""
    with pytest.raises(ValueError):
        evaluate_heat(
            graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_COOL_C), rain_depth_mm=bad
        )


def test_a_negative_rainfall_depth_is_rejected():
    with pytest.raises(ValueError):
        evaluate_heat(
            graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_COOL_C), rain_depth_mm=-5.0
        )


@pytest.mark.parametrize("bad", ["25", None, True, [25.0]])
def test_a_non_numeric_rainfall_depth_is_rejected(bad):
    with pytest.raises(TypeError):
        evaluate_heat(
            graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_COOL_C), rain_depth_mm=bad
        )


def test_valid_rainfall_depths_are_still_accepted():
    for depth in (0.0, 0, 25.0, 1e-6):
        result = evaluate_heat(
            graph_with_heat_sensitive_power(), Heat(temperature_c=HEAT_COOL_C), rain_depth_mm=depth
        )
        assert result.hazard["rain_depth_mm"] == pytest.approx(float(depth))


# ---------------------------------------------------------------------------
# 16. H4: unsupported multi-graphs are rejected clearly
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("builder", [nx.MultiGraph, nx.MultiDiGraph])
def test_multi_graphs_are_rejected_with_a_clear_type_error(builder):
    graph = builder()
    graph.add_node("P1", layer="power", capacity_mw=8.0, load_mw=4.0, heat_sensitive=True)
    graph.add_node("D1", layer="drainage", capacity_m3s=1.0, storage_m3=0.0, area_ha=0.0)
    graph.add_edge("D1", "P1", link="power")

    with pytest.raises(TypeError, match="multi-graph"):
        evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))


@pytest.mark.parametrize("builder", [nx.MultiGraph, nx.MultiDiGraph])
def test_multi_graphs_are_rejected_on_the_rainfall_path_too(builder):
    """The shared boundary rejects them for every entry point, not just heat."""
    graph = builder()
    graph.add_node("D1", layer="drainage", capacity_m3s=1.0, storage_m3=0.0, area_ha=1.0)

    with pytest.raises(TypeError, match="multi-graph"):
        cascade_engine.evaluate(graph, hazard_model.Hazard(rain_depth_mm=25.0))


def test_simple_and_directed_graphs_are_still_accepted():
    for builder in (nx.Graph, nx.DiGraph):
        graph = builder()
        graph.add_node("P1", layer="power", capacity_mw=8.0, load_mw=4.0, heat_sensitive=True)
        result = evaluate_heat(graph, Heat(temperature_c=HEAT_HOT_C))

        assert result.heat_states == {"P1": STATE_FAILED}


# ---------------------------------------------------------------------------
# 17. H6 and H8: configuration invariants and the marker contract
# ---------------------------------------------------------------------------


def test_the_live_heat_configuration_satisfies_its_invariants():
    config.validate_heat_config()  # must not raise for the shipped constants


@pytest.mark.parametrize(
    "stress_c, failure_c, stress_factor, failure_factor",
    [
        (45.0, 35.0, 0.80, 0.00),  # stress above failure
        (40.0, 40.0, 0.80, 0.00),  # stress equal to failure
        (35.0, 45.0, 0.20, 0.80),  # inverted factors: capacity rises with heat
        (35.0, 45.0, 1.50, 0.00),  # stress factor above 1
        (35.0, 45.0, 0.80, -0.50),  # negative failure factor
    ],
)
def test_invalid_heat_configurations_are_rejected(
    stress_c, failure_c, stress_factor, failure_factor
):
    with pytest.raises(ValueError):
        config.validate_heat_config(stress_c, failure_c, stress_factor, failure_factor)


def test_the_configuration_validator_accepts_the_documented_defaults():
    config.validate_heat_config(35.0, 45.0, 0.80, 0.00)


def test_the_validator_reads_the_live_constants_by_default(monkeypatch):
    monkeypatch.setattr(config, "HEAT_STRESS_TEMPERATURE_C", 50.0)

    with pytest.raises(ValueError, match="HEAT_STRESS_TEMPERATURE_C"):
        config.validate_heat_config()


@pytest.mark.parametrize("value", [True, "true", "TRUE", " true ", "1", "yes", "on", 1])
def test_documented_true_spellings_enable_the_marker(value):
    """H8: the accepted boolean spellings are a documented contract."""
    assert heat_model.is_heat_sensitive({config.HEAT_SENSITIVE_ATTRIBUTE: value}) is True


@pytest.mark.parametrize(
    "value",
    [False, None, "false", "False", "FALSE", " false ", "0", "no", "off", "", 0, 0.0],
)
def test_documented_false_spellings_disable_the_marker(value):
    assert heat_model.is_heat_sensitive({config.HEAT_SENSITIVE_ATTRIBUTE: value}) is False


@pytest.mark.parametrize("value", ["maybe", "2", [1], {"a": 1}, 2, -1])
def test_undocumented_marker_spellings_are_rejected_by_the_helper(value):
    """A typo is a caller error; only ``is_heat_sensitive`` softens it to False."""
    with pytest.raises(TypeError):
        heat_model._flag_is_true(value, config.HEAT_SENSITIVE_ATTRIBUTE)
    assert heat_model.is_heat_sensitive({config.HEAT_SENSITIVE_ATTRIBUTE: value}) is False


def test_the_two_marker_spelling_sets_do_not_overlap():
    assert heat_model._TRUE_STRINGS.isdisjoint(heat_model._FALSE_STRINGS)


# ---------------------------------------------------------------------------
# 18. H9: the exported per-node state helper
# ---------------------------------------------------------------------------


def test_heat_states_from_graph_classifies_only_opted_in_nodes():
    states = heat_model.heat_states_from_graph(
        graph_with_heat_sensitive_facilities(), HEAT_HOT_C + 20.0
    )

    assert states == {"D2": STATE_FAILED, "R2": STATE_FAILED, "clinic": STATE_FAILED}


def test_heat_states_from_graph_honours_an_asset_exposure_override():
    graph = graph_with_heat_sensitive_power()
    graph.nodes["P1"][config.HEAT_EXPOSURE_ATTRIBUTE] = HEAT_COOL_C

    states = heat_model.heat_states_from_graph(graph, HEAT_HOT_C)

    assert states == {"P1": STATE_NORMAL}


def test_heat_states_from_graph_is_deterministically_ordered():
    graph = graph_with_heat_sensitive_facilities()

    first = heat_model.heat_states_from_graph(graph, HEAT_HOT_C)
    second = heat_model.heat_states_from_graph(graph, HEAT_HOT_C)

    assert first == second
    assert list(first) == sorted(first)


def test_heat_states_from_graph_handles_none_and_empty_graphs():
    assert heat_model.heat_states_from_graph(None, HEAT_HOT_C) == {}
    assert heat_model.heat_states_from_graph(nx.Graph(), HEAT_HOT_C) == {}


def test_heat_states_from_graph_agrees_with_evaluate_heat():
    graph = graph_with_heat_sensitive_facilities()

    assert heat_model.heat_states_from_graph(graph, HEAT_HOT_C) == heat_model.evaluate_heat(
        graph, Heat(temperature_c=HEAT_HOT_C)
    ).asset_states
