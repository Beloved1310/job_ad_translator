"""API tests: real HTTP routes, fake model. No network."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app, get_model_client
from tests.fakes import ADVERT, FakeModel


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A test client whose model is the fake one."""
    app.dependency_overrides[get_model_client] = lambda: FakeModel()
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_translate_returns_the_checked_result(client: TestClient) -> None:
    response = client.post("/api/translate", json={"advert": ADVERT})
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "Senior AI Engineer"
    assert body["requirements"][0]["grounded"] is True
    assert set(body["usage"]) == {"input_tokens", "output_tokens", "time_ms"}


def test_model_failure_returns_friendly_503(client: TestClient) -> None:
    app.dependency_overrides[get_model_client] = lambda: FakeModel(fail=True)
    response = client.post("/api/translate", json={"advert": ADVERT})
    assert response.status_code == 503
    assert "saved example" in response.json()["error"]


def test_bad_model_output_returns_502(client: TestClient) -> None:
    app.dependency_overrides[get_model_client] = lambda: FakeModel(reply="not json")
    response = client.post("/api/translate", json={"advert": ADVERT})
    assert response.status_code == 502


def test_home_page_and_samples_are_served(client: TestClient) -> None:
    assert client.get("/").status_code == 200
    assert client.get("/samples/sample_result.json").status_code == 200
