import uuid
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


import app.db.session as _session_module
import app.main as _main_module
from app.core.limiter import limiter 
from app.main import app


def _use_db(db_url: str) -> None:
    new_engine = create_async_engine(db_url)

    @event.listens_for(new_engine.sync_engine, "connect")
    def _register_sqlite_functions(dbapi_connection, _connection_record) -> None:
        dbapi_connection.create_function("gen_random_uuid", 0, lambda: str(uuid.uuid4()))
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

    new_session_local = async_sessionmaker(
        bind=new_engine, class_=AsyncSession, expire_on_commit=False
    )

    _session_module.engine = new_engine
    _session_module.SessionLocal = new_session_local

    _main_module.engine = new_engine
    _main_module.SessionLocal = new_session_local


@pytest.fixture(autouse=True)
def fresh_db(tmp_path) -> Generator[None, None, None]:
    db_file = tmp_path / f"{uuid.uuid4().hex}.db"
    _use_db(f"sqlite+aiosqlite:///{db_file}")
    limiter.reset()
    yield


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client

