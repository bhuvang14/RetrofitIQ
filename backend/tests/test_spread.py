"""Knock-on from one area to the areas around it."""

from jsonschema import Draft202012Validator

from test_areas import AREA, client, schema

from app import spread


def post(area=AREA, **values):
    body = {"rain_depth_mm": 80, "duration_hours": 1, **values}
    Draft202012Validator(schema("area-spread-request.schema.json")).validate(body)
    return client.post(f"/api/v1/areas/{area}/spread", json=body)


def inside():
    built = spread.areas._built(AREA.removeprefix("area_"))
    return {n["id"] for n in built["payload"]["nodes"]}


def test_it_reports_only_assets_outside_the_area():
    body = post().json()
    Draft202012Validator(schema("area-spread-response.schema.json")).validate(body)
    listed = body["drains"] + body["roads"] + body["facilities"]
    assert listed and not {item["asset_id"] for item in listed} & inside()
    assert body["summary"]["drains"] == len(body["drains"])
    assert all(d["extra_overflow_m3"] > 0 for d in body["drains"])


def test_no_rain_and_no_power_cut_means_no_knock_on():
    summary = post(rain_depth_mm=0).json()["summary"]
    assert not any(summary.values())


def test_an_area_it_cannot_build_is_not_found():
    assert post("koramangala_80ft_real").status_code == 404
