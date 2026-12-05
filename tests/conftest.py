import os
import tempfile
import pytest

@pytest.fixture(autouse=True)
def isolated_database(monkeypatch):
    with tempfile.TemporaryDirectory() as directory:
        monkeypatch.setenv("DATABASE_PATH", os.path.join(directory, "test.db"))
        from app.config import get_settings
        get_settings.cache_clear()
        yield
        get_settings.cache_clear()
