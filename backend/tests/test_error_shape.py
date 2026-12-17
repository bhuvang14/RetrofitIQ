"""Every failure answers in one shape and leaks no internals."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app, raise_server_exceptions=False)
DEEPLY_NESTED = '{"a":' + "[" * 20000 + "]" * 20000 + "}"
POSTS = ["/api/simulate", "/api/sensitivity", "/api/copilot", "/api/v1/city/simulate",
         "/api/v1/areas/area_dr_c001_00186/spread"]


def assert_shape(response, status):
    assert response.status_code == status
    assert {"error_code", "message", "request_id"} <= set(response.json())
    assert "Traceback" not in response.text


@pytest.mark.parametrize("url", POSTS)
def test_a_body_that_cannot_be_parsed(url):
    response = client.post(url, content=DEEPLY_NESTED, headers={"Content-Type": "application/json"})
    assert_shape(response, 400)


def test_an_unknown_path_and_a_wrong_method():
    assert_shape(client.get("/api/nothing-here"), 404)
    assert_shape(client.get("/api/simulate"), 405)
