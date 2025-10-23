import pytest
import asyncio
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.engine import DatabaseConfig


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def db_config() -> AsyncGenerator[DatabaseConfig, None]:
    """Create a test database configuration."""
    config = DatabaseConfig("sqlite+aiosqlite:///:memory:")
    await config.create_tables()
    yield config
    await config.drop_tables()
    await config.close()


@pytest.fixture(scope="function")
async def db_session(db_config: DatabaseConfig) -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    async with db_config.session_maker() as session:
        yield session
        await session.rollback()
