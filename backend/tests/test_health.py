from collections.abc import Generator
from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.database import get_db
from app.main import create_app


class _HealthySession:
    def __init__(self) -> None:
        self.executed_queries: list[str] = []

    def execute(self, statement: object) -> int:
        self.executed_queries.append(str(statement))
        return 1


class _UnreachableSession:
    def execute(self, _statement: object) -> None:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))


def test_health_returns_ok_when_database_reachable() -> None:
    app = create_app()
    fake_session = _HealthySession()

    def override_get_db() -> Generator[_HealthySession, None, None]:
        yield fake_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["database"] == "connected"
    assert payload["version"] == "1.1.0"
    assert datetime.fromisoformat(payload["timestamp"].replace("Z", "+00:00")) is not None
    assert fake_session.executed_queries == ["SELECT 1"]


def test_health_returns_degraded_without_leaking_db_details() -> None:
    app = create_app()

    def override_get_db() -> Generator[_UnreachableSession, None, None]:
        yield _UnreachableSession()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "degraded"
    assert payload["database"] == "unreachable"
    assert "connection refused" not in response.text
    assert "postgresql" not in response.text
