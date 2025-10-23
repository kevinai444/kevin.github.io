import pytest
from src.database.models.literature import Literature
from src.database.models.session import Session
from src.database.repositories.literature_repository import LiteratureRepository
from src.database.repositories.session_repository import SessionRepository


class TestLiteratureRepository:
    """Test LiteratureRepository CRUD operations."""
    
    @pytest.mark.asyncio
    async def test_create_literature(self, db_session):
        """Test creating literature."""
        repo = LiteratureRepository(db_session)
        literature = Literature(
            title="Test Paper",
            authors="John Doe",
            publication_year=2023,
            doi="10.1234/test.2023"
        )
        
        created = await repo.create(literature)
        assert created.id is not None
        assert created.title == "Test Paper"
        assert created.doi == "10.1234/test.2023"
    
    @pytest.mark.asyncio
    async def test_get_by_doi(self, db_session):
        """Test getting literature by DOI."""
        repo = LiteratureRepository(db_session)
        literature = Literature(
            title="Test Paper",
            doi="10.1234/unique.2023"
        )
        await repo.create(literature)
        
        retrieved = await repo.get_by_doi("10.1234/unique.2023")
        assert retrieved is not None
        assert retrieved.doi == "10.1234/unique.2023"
    
    @pytest.mark.asyncio
    async def test_get_by_session_id(self, db_session):
        """Test getting literature by session ID."""
        session_repo = SessionRepository(db_session)
        session = Session(name="Test Session", status="active")
        created_session = await session_repo.create(session)
        
        repo = LiteratureRepository(db_session)
        lit1 = Literature(title="Paper 1", session_id=created_session.id)
        lit2 = Literature(title="Paper 2", session_id=created_session.id)
        
        await repo.create(lit1)
        await repo.create(lit2)
        
        session_literature = await repo.get_by_session_id(created_session.id)
        assert len(session_literature) == 2
    
    @pytest.mark.asyncio
    async def test_search_by_title(self, db_session):
        """Test searching literature by title."""
        repo = LiteratureRepository(db_session)
        lit1 = Literature(title="Machine Learning in Practice")
        lit2 = Literature(title="Deep Learning Fundamentals")
        lit3 = Literature(title="Statistical Analysis")
        
        await repo.create(lit1)
        await repo.create(lit2)
        await repo.create(lit3)
        
        results = await repo.search_by_title("Learning")
        assert len(results) == 2
    
    @pytest.mark.asyncio
    async def test_search_by_author(self, db_session):
        """Test searching literature by author."""
        repo = LiteratureRepository(db_session)
        lit1 = Literature(title="Paper 1", authors="Alice Smith, Bob Jones")
        lit2 = Literature(title="Paper 2", authors="Alice Smith, Carol White")
        lit3 = Literature(title="Paper 3", authors="David Brown")
        
        await repo.create(lit1)
        await repo.create(lit2)
        await repo.create(lit3)
        
        results = await repo.search_by_author("Alice")
        assert len(results) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_year_range(self, db_session):
        """Test getting literature by year range."""
        repo = LiteratureRepository(db_session)
        lit1 = Literature(title="Paper 2020", publication_year=2020)
        lit2 = Literature(title="Paper 2021", publication_year=2021)
        lit3 = Literature(title="Paper 2023", publication_year=2023)
        
        await repo.create(lit1)
        await repo.create(lit2)
        await repo.create(lit3)
        
        results = await repo.get_by_year_range(2020, 2021)
        assert len(results) == 2
    
    @pytest.mark.asyncio
    async def test_search(self, db_session):
        """Test general search across multiple fields."""
        repo = LiteratureRepository(db_session)
        lit1 = Literature(
            title="Neural Networks",
            authors="Dr. Smith",
            abstract="A study on neural networks"
        )
        lit2 = Literature(
            title="Database Systems",
            authors="Dr. Jones",
            keywords="neural, networks, AI"
        )
        lit3 = Literature(
            title="Web Development",
            authors="Dr. Brown"
        )
        
        await repo.create(lit1)
        await repo.create(lit2)
        await repo.create(lit3)
        
        results = await repo.search("neural")
        assert len(results) == 2
