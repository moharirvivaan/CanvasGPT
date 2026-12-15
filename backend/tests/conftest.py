"""Give each test session a disposable local database and its own Redis keys."""

import asyncio
from uuid import uuid4

import asyncpg
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from canvasgpt.config import settings

# Set this before importing the API or its database engine.
settings.canvasgpt_database = f"canvasgpt_test_{uuid4().hex}"


async def manage_database(*, create: bool):
    conn = await asyncpg.connect(
        host="127.0.0.1",
        port=settings.postgres_port,
        user="canvasgpt",
        password=settings.postgres_password,
        database="postgres",
    )
    try:
        name = settings.canvasgpt_database
        assert name.startswith("canvasgpt_test_")
        if create:
            await conn.execute(f'CREATE DATABASE "{name}"')
        else:
            await conn.execute(f'DROP DATABASE "{name}"')
    finally:
        await conn.close()


@pytest.fixture(scope="session", autouse=True)
def database():
    asyncio.run(manage_database(create=True))
    try:
        command.upgrade(Config("alembic.ini"), "head")
        yield
    finally:
        asyncio.run(manage_database(create=False))


@pytest.fixture
def client():
    from canvasgpt.api import app

    with TestClient(app) as test_client:
        yield test_client
