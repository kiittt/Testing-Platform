from fastapi.testclient import TestClient

from app.core.exceptions import AppException
from app.main import create_app


def test_app_exception_response_shape() -> None:
    app = create_app()

    @app.get("/raise-app-error")
    async def raise_app_error() -> None:
        raise AppException("business error", code=40001, status_code=400)

    client = TestClient(app)
    response = client.get("/raise-app-error")

    assert response.status_code == 400
    assert response.json() == {"code": 40001, "message": "business error", "data": None}


def test_http_exception_response_shape() -> None:
    app = create_app()
    client = TestClient(app)
    response = client.get("/not-found")

    assert response.status_code == 404
    assert response.json()["code"] == 404
    assert response.json()["data"] is None
