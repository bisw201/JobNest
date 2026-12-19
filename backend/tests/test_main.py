
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_app_exists():
    assert app is not None


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status" : "healthy"}


def test_show_registered_routes():

    routes = app.openapi()["paths"]

    for path in routes:
        print(path)


