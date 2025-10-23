from typing import Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from src.database.models.reference import Reference
from src.database.repositories.base import BaseRepository


class ReferenceRepository(BaseRepository[Reference]):
    """Repository for Reference model operations."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Reference, session)
    
    async def get_by_doi(self, doi: str) -> Optional[Reference]:
        """Get reference by DOI."""
        statement = select(Reference).where(Reference.doi == doi)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
    
    async def get_by_citation_key(self, citation_key: str) -> Optional[Reference]:
        """Get reference by citation key."""
        statement = select(Reference).where(Reference.citation_key == citation_key)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
    
    async def get_by_isbn(self, isbn: str) -> Optional[Reference]:
        """Get reference by ISBN."""
        statement = select(Reference).where(Reference.isbn == isbn)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
    
    async def get_by_type(self, reference_type: str, limit: int = 100, offset: int = 0) -> Sequence[Reference]:
        """Get all references by type."""
        statement = select(Reference).where(Reference.reference_type == reference_type).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def search_by_title(self, title: str, limit: int = 100) -> Sequence[Reference]:
        """Search references by title (case-insensitive partial match)."""
        statement = select(Reference).where(Reference.title.ilike(f"%{title}%")).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def search_by_author(self, author: str, limit: int = 100) -> Sequence[Reference]:
        """Search references by author (case-insensitive partial match)."""
        statement = select(Reference).where(Reference.authors.ilike(f"%{author}%")).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_year_range(self, start_year: int, end_year: int, limit: int = 100) -> Sequence[Reference]:
        """Get references within a publication year range."""
        statement = select(Reference).where(
            Reference.publication_year >= start_year,
            Reference.publication_year <= end_year
        ).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def search(self, query: str, limit: int = 100) -> Sequence[Reference]:
        """Search references across multiple fields."""
        statement = select(Reference).where(
            or_(
                Reference.title.ilike(f"%{query}%"),
                Reference.authors.ilike(f"%{query}%")
            )
        ).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
