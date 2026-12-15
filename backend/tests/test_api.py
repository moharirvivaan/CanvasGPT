from fastapi.testclient import TestClient

from canvasgpt.api import app


def test_local_stack_and_course():
    with TestClient(app) as client:
        status = client.get("/api/health").json()
        assert status["database"] and status["vector"] and status["redis"]
        assert isinstance(status["worker"], bool)
        courses = client.get("/api/courses").json()
        assert [c["name"] for c in courses].count("Probability") == 1


def test_database_has_no_default_password(monkeypatch):
    import pytest
    from pydantic import ValidationError

    from canvasgpt.config import Settings

    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)
    with pytest.raises(ValidationError, match="postgres_password"):
        Settings(_env_file=None)
