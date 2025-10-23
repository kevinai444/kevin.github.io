import pytest
from src.database.models.reference import Reference
from src.database.repositories.reference_repository import ReferenceRepository


class TestReferenceRepository:
    """Test ReferenceRepository CRUD operations."""
    
    @pytest.mark.asyncio
    async def test_create_reference(self, db_session):
        """Test creating a reference."""
        repo = ReferenceRepository(db_session)
        reference = Reference(
            title="Important Book",
            authors="Author Name",
            publication_year=2020,
            doi="10.1234/book.2020",
            citation_key="author2020",
            reference_type="book"
        )
        
        created = await repo.create(reference)
        assert created.id is not None
        assert created.title == "Important Book"
        assert created.citation_key == "author2020"
    
    @pytest.mark.asyncio
    async def test_get_by_doi(self, db_session):
        """Test getting reference by DOI."""
        repo = ReferenceRepository(db_session)
        reference = Reference(
            title="Unique Reference",
            doi="10.9999/unique.2023",
            citation_key="unique2023"
        )
        await repo.create(reference)
        
        retrieved = await repo.get_by_doi("10.9999/unique.2023")
        assert retrieved is not None
        assert retrieved.doi == "10.9999/unique.2023"
    
    @pytest.mark.asyncio
    async def test_get_by_citation_key(self, db_session):
        """Test getting reference by citation key."""
        repo = ReferenceRepository(db_session)
        reference = Reference(
            title="Cited Work",
            citation_key="smith2023",
            authors="Smith, J."
        )
        await repo.create(reference)
        
        retrieved = await repo.get_by_citation_key("smith2023")
        assert retrieved is not None
        assert retrieved.citation_key == "smith2023"
    
    @pytest.mark.asyncio
    async def test_get_by_type(self, db_session):
        """Test getting references by type."""
        repo = ReferenceRepository(db_session)
        ref1 = Reference(title="Book 1", reference_type="book", citation_key="book1")
        ref2 = Reference(title="Book 2", reference_type="book", citation_key="book2")
        ref3 = Reference(title="Article 1", reference_type="article", citation_key="article1")
        
        await repo.create(ref1)
        await repo.create(ref2)
        await repo.create(ref3)
        
        books = await repo.get_by_type("book")
        assert len(books) == 2
    
    @pytest.mark.asyncio
    async def test_search_by_author(self, db_session):
        """Test searching references by author."""
        repo = ReferenceRepository(db_session)
        ref1 = Reference(title="Paper 1", authors="Alice Smith, Bob Jones", citation_key="smith2020")
        ref2 = Reference(title="Paper 2", authors="Alice Smith, Carol White", citation_key="smith2021")
        ref3 = Reference(title="Paper 3", authors="David Brown", citation_key="brown2020")
        
        await repo.create(ref1)
        await repo.create(ref2)
        await repo.create(ref3)
        
        results = await repo.search_by_author("Alice")
        assert len(results) == 2
    
    @pytest.mark.asyncio
    async def test_get_by_year_range(self, db_session):
        """Test getting references by year range."""
        repo = ReferenceRepository(db_session)
        ref1 = Reference(title="Old Book", publication_year=2010, citation_key="old2010")
        ref2 = Reference(title="Recent Book", publication_year=2020, citation_key="recent2020")
        ref3 = Reference(title="New Book", publication_year=2023, citation_key="new2023")
        
        await repo.create(ref1)
        await repo.create(ref2)
        await repo.create(ref3)
        
        recent = await repo.get_by_year_range(2020, 2023)
        assert len(recent) == 2
