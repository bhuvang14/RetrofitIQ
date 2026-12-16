"""Combined rainfall, heat, wind and air quality on the synthetic corridor."""

from __future__ import annotations

import pytest

from geospatial import loader
from src import cascade_engine, config, hazard_model, heat_model, scenario

GRAPH = loader.load_corridor()
AREA = sum(data.get("area_ha", 0.0) for _n, data in GRAPH.nodes(data=True))


def make(rain=0.0, temperature=None, gust=None, aqi=None, **extra):
    return scenario.Scenario(
        rain=hazard_model.Hazard(rain_depth_mm=rain, catchment_area_ha=AREA),
        heat=None if temperature is None else heat_model.Heat(temperature),
        wind_gust_kmh=gust, aqi=aqi, **extra)


def run(upgrades=None, **hazards):
    return scenario.evaluate_scenario(GRAPH, make(**hazards), upgrades)


STORM = {"rain": 20.0, "gust": 80.0}
HOT_STILL = {"temperature": 46.0, "gust": 5.0, "aqi": 250}


# -- rain and heat together --------------------------------------------------

def test_no_active_hazard_loses_nothing():
    result = run()
    assert make().active_hazards() == []
    assert result.cascade.service_loss == 0 and not result.cascade.blocked_roads


def test_rain_only_matches_the_plain_rainfall_cascade():
    plain = cascade_engine.evaluate(GRAPH, make(rain=20).rain)
    assert run(rain=20).cascade.as_dict() == plain.as_dict()


@pytest.mark.parametrize("hazards", [{"rain": 20, "temperature": 46}, STORM, HOT_STILL])
def test_combined_runs_are_deterministic_and_leave_the_graph_alone(hazards):
    attributes = dict(GRAPH.nodes(data=True))
    assert run(**hazards).cascade.as_dict() == run(**hazards).cascade.as_dict()
    assert dict(GRAPH.nodes(data=True)) == attributes


@pytest.mark.parametrize("hazards", [{"rain": 20, "temperature": 46}, STORM, HOT_STILL])
def test_states_stay_consistent_through_t0_to_t3(hazards):
    cascade = run(**hazards).cascade
    steps = cascade.steps
    assert steps["t0_baseline"]["service_loss"] == 0
    assert set(steps["t2_cascade"]["blocked_roads"]) == cascade.blocked_roads
    assert set(steps["t1_direct_stress"]["failed_power_nodes"]) == cascade.failed_power_nodes
    lost = {item["facility"] for item in steps["t3_service_impact"]["lost_facilities"]}
    assert lost == cascade.lost_facilities
    assert lost == (cascade.unreachable_facilities | cascade.unpowered_facilities
                    | cascade.over_capacity_facilities)
    assert cascade.service_loss == sum(cascade.lost_priority_weight.values())


@pytest.mark.parametrize("hazards", [{"rain": 60, "temperature": 46}, STORM, {"rain": 100, "gust": 90}])
def test_water_volume_balance_still_holds(hazards):
    step = run(**hazards).cascade.steps["t1_direct_stress"]
    assert step["mass_balance_residual_m3"] == pytest.approx(0, abs=1e-6)
    assert step["discharged_m3"] + step["total_stored_m3"] + step["total_overflow_m3"] \
        == pytest.approx(step["runoff_volume_m3"])


@pytest.mark.parametrize("temperature, factor, state", [
    (35, 1.0, "stressed"), (40, 0.9, "stressed"), (45, 0.0, "failed")])
def test_heat_derates_the_substations(temperature, factor, state):
    cascade = run(temperature=temperature).cascade
    assert cascade.heat_states == {"pw_koramangala_sub": state, "pw_stp_sub": state}
    assert cascade.derated_fraction.get("pw_stp_sub", 0.0) == pytest.approx(1 - factor)


def test_heat_thresholds_are_editable_per_run():
    heat = heat_model.Heat(40, stress_temperature_c=30, failure_temperature_c=38)
    result = scenario.evaluate_scenario(GRAPH, scenario.Scenario(rain=make().rain, heat=heat))
    assert result.cascade.failed_power_nodes == {"pw_koramangala_sub", "pw_stp_sub"}
    with pytest.raises(ValueError):
        heat_model.Heat(40, stress_temperature_c=50, failure_temperature_c=40)


def test_upgrading_a_substation_restores_the_services_it_feeds():
    before = run(temperature=46).cascade
    after = run(temperature=46, upgrades={"UPG-005"}).cascade
    assert before.unpowered_facilities == {"f_hospital", "f_clinic", "f_shelter", "f_school", "f_water_station"}
    assert after.unpowered_facilities == {"f_school", "f_water_station"}
    assert after.stopped_pumps == set()
    assert after.service_loss < before.service_loss


# -- wind --------------------------------------------------------------------

def test_wind_at_or_below_the_limit_changes_nothing():
    calm = run(rain=20).cascade.as_dict()
    assert run(rain=20, gust=config.WIND_GUST_LIMIT_KMH).cascade.as_dict() == calm


def test_wind_above_the_limit_fails_exposed_assets():
    result = run(gust=61)
    assert result.wind.obstructed_roads == ("rd_clinic_spur", "rd_school_spur", "rd_water_spur")
    assert result.wind.downed_power == ("pw_stp_sub",)
    assert result.cascade.blocked_roads == set(result.wind.obstructed_roads)
    assert result.cascade.failed_power_nodes == {"pw_stp_sub"}
    assert result.cascade.lost_facilities == {"f_clinic", "f_school", "f_water_station"}


def test_debris_reduces_drain_capacity_so_overflow_rises():
    calm, windy = run(rain=20).cascade, run(rain=20, gust=80).cascade
    assert windy.drain_overflow_m3["dr_stp_inlet"] > calm.drain_overflow_m3["dr_stp_inlet"]
    assert windy.service_loss >= calm.service_loss


def test_the_gust_limit_is_editable():
    assert run(gust=80, wind_gust_limit_kmh=100).cascade.blocked_roads == set()


def test_road_hardening_does_not_clear_a_fallen_tree():
    assert "rd_clinic_spur" in run(gust=80, upgrades={"UPG-008"}).cascade.blocked_roads


# -- air quality -------------------------------------------------------------

@pytest.mark.parametrize("value, band", [
    (0, "Good"), (50, "Good"), (51, "Satisfactory"), (101, "Moderate"), (201, "Poor"),
    (301, "Very Poor"), (401, "Severe"), (500, "Severe")])
def test_cpcb_bands(value, band):
    assert scenario.aqi_band(value) == band


@pytest.mark.parametrize("value", [-1, 501, float("nan")])
def test_impossible_aqi_is_rejected(value):
    with pytest.raises(ValueError):
        make(aqi=value)


@pytest.mark.parametrize("hazards", [{}, {"rain": 30}, STORM])
def test_air_quality_never_changes_physical_states(hazards):
    clean, smoggy = run(**hazards), run(**hazards, aqi=480)
    assert smoggy.cascade.as_dict() == clean.cascade.as_dict()
    assert smoggy.air_quality["band"] == "Severe"
    assert smoggy.air_quality["clinic_demand_factor"] > 1
    assert clean.air_quality is None


# -- compound presets --------------------------------------------------------

def test_storm_preset_hazards():
    assert make(**STORM).active_hazards() == ["rainfall", "wind"]
    result = run(**STORM)
    assert result.wind.debris_drains and result.cascade.service_loss > 0


def test_hot_still_day_preset_hazards():
    assert make(**HOT_STILL).active_hazards() == ["heat", "wind", "air_quality"]
    result = run(**HOT_STILL)
    assert result.wind.obstructed_roads == () and result.air_quality["band"] == "Poor"
    assert result.cascade.failed_power_nodes == {"pw_koramangala_sub", "pw_stp_sub"}
