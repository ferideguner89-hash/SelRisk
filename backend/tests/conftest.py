import os
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.database import get_db, make_engine
from app.main import app


@pytest.fixture
def database(monkeypatch):
    url = os.getenv("SELRISK_TEST_DATABASE_URL")
    if not url:
        pytest.skip("SELRISK_TEST_DATABASE_URL ile PostgreSQL test sunucusu belirtilmeli.")

    schema = "test_selrisk_" + uuid4().hex
    admin = make_engine(url)
    with admin.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    scoped_url = make_url(url).update_query_dict({"options": f"-csearch_path={schema}"})
    monkeypatch.setenv("SELRISK_DATABASE_URL", scoped_url.render_as_string(hide_password=False))
    get_settings.cache_clear()
    engine = make_engine()
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    try:
        command.upgrade(config, "head")
        yield (sessionmaker(engine, expire_on_commit=False), config)
    finally:
        engine.dispose()
        get_settings.cache_clear()
        with admin.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        admin.dispose()


@pytest.fixture
def client(database):
    sessions, _ = database

    def test_db():
        with sessions() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db, None)
