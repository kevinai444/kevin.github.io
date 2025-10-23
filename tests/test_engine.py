import pytest
from src.database.engine import DatabaseConfig, init_db, get_session
from src.database.models import Session


class TestDatabaseEngine:
    """Test database engine and connection management."""
    
    @pytest.mark.asyncio
    async def test_database_config_creation(self):
        """Test DatabaseConfig instantiation."""
        config = DatabaseConfig("sqlite+aiosqlite:///:memory:")
        assert config.database_url == "sqlite+aiosqlite:///:memory:"
        assert config._engine is None
        assert config._session_maker is None
        await config.close()
    
    @pytest.mark.asyncio
    async def test_engine_creation(self):
        """Test engine creation."""
        config = DatabaseConfig("sqlite+aiosqlite:///:memory:")
        engine = config.engine
        assert engine is not None
        assert config._engine is not None
        await config.close()
    
    @pytest.mark.asyncio
    async def test_session_maker_creation(self):
        """Test session maker creation."""
        config = DatabaseConfig("sqlite+aiosqlite:///:memory:")
        session_maker = config.session_maker
        assert session_maker is not None
        assert config._session_maker is not None
        await config.close()
    
    @pytest.mark.asyncio
    async def test_create_tables(self):
        """Test table creation."""
        config = DatabaseConfig("sqlite+aiosqlite:///:memory:")
        await config.create_tables()
        
        async with config.session_maker() as session:
            pass
        
        await config.close()
    
    @pytest.mark.asyncio
    async def test_drop_tables(self):
        """Test table dropping."""
        config = DatabaseConfig("sqlite+aiosqlite:///:memory:")
        await config.create_tables()
        await config.drop_tables()
        await config.close()
    
    @pytest.mark.asyncio
    async def test_init_db(self):
        """Test database initialization."""
        await init_db("sqlite+aiosqlite:///:memory:")
    
    @pytest.mark.asyncio
    async def test_get_session(self):
        """Test session retrieval."""
        await init_db("sqlite+aiosqlite:///:memory:")
        
        async for session in get_session("sqlite+aiosqlite:///:memory:"):
            assert session is not None
            break
