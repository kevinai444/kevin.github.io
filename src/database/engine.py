from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel


def _import_models():
    """Import all models to ensure they're registered with SQLModel metadata."""
    import src.database.models.base  # noqa: F401
    import src.database.models.session  # noqa: F401
    import src.database.models.literature  # noqa: F401
    import src.database.models.evaluation  # noqa: F401
    import src.database.models.proposal  # noqa: F401
    import src.database.models.review  # noqa: F401
    import src.database.models.reference  # noqa: F401
    import src.database.models.associations  # noqa: F401


class DatabaseConfig:
    """Database configuration and connection management."""
    
    def __init__(self, database_url: str = "sqlite+aiosqlite:///./research.db"):
        self.database_url = database_url
        self._engine: AsyncEngine | None = None
        self._session_maker: sessionmaker | None = None
    
    @property
    def engine(self) -> AsyncEngine:
        """Get or create the async database engine."""
        if self._engine is None:
            self._engine = create_async_engine(
                self.database_url,
                echo=False,
                future=True,
                connect_args={"check_same_thread": False} if "sqlite" in self.database_url else {}
            )
        return self._engine
    
    @property
    def session_maker(self) -> sessionmaker:
        """Get or create the session maker."""
        if self._session_maker is None:
            self._session_maker = sessionmaker(
                bind=self.engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autocommit=False,
                autoflush=False
            )
        return self._session_maker
    
    async def create_tables(self) -> None:
        """Create all database tables."""
        _import_models()
        
        async with self.engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
    
    async def drop_tables(self) -> None:
        """Drop all database tables."""
        _import_models()
        
        async with self.engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.drop_all)
    
    async def close(self) -> None:
        """Close the database connection."""
        if self._engine is not None:
            await self._engine.dispose()
            self._engine = None
            self._session_maker = None


# Global database configuration instance
_db_config: DatabaseConfig | None = None


def get_engine(database_url: str = "sqlite+aiosqlite:///./research.db") -> AsyncEngine:
    """Get the database engine instance."""
    global _db_config
    if _db_config is None:
        _db_config = DatabaseConfig(database_url)
    return _db_config.engine


async def get_session(database_url: str = "sqlite+aiosqlite:///./research.db") -> AsyncGenerator[AsyncSession, None]:
    """Get an async database session."""
    global _db_config
    if _db_config is None:
        _db_config = DatabaseConfig(database_url)
    
    async with _db_config.session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db(database_url: str = "sqlite+aiosqlite:///./research.db") -> None:
    """Initialize the database by creating all tables."""
    global _db_config
    if _db_config is None:
        _db_config = DatabaseConfig(database_url)
    await _db_config.create_tables()


async def close_db() -> None:
    """Close the database connection."""
    global _db_config
    if _db_config is not None:
        await _db_config.close()
        _db_config = None
