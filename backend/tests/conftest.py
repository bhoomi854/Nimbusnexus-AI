import pytest
from app.main import app
from app.services.auth_service import authenticated


@pytest.fixture
def weather_unit():
    """Isolate weather unit tests. Integration tests use actual cookies."""
    app.dependency_overrides[authenticated] = lambda: {}
    try:
        yield
    finally:
        app.dependency_overrides.pop(authenticated, None)
