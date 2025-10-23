from typing import Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from src.database.models.literature import Literature
from src.database.repositories.base import BaseRepository


class LiteratureRepository(BaseRepository[Literature]):
    """Repository for Literature model operations."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Literature, session)
    
    async def get_by_doi(self, doi: str) -> Optional[Literature]:
        """Get literature by DOI."""
        statement = select(Literature).where(Literature.doi == doi)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
    
    async def get_by_session_id(self, session_id: int, limit: int = 100, offset: int = 0) -> Sequence[Literature]:
        """Get all literature for a session."""
        statement = select(Literature).where(Literature.session_id == session_id).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def search_by_title(self, title: str, limit: int = 100) -> Sequence[Literature]:
        """Search literature by title (case-insensitive partial match)."""
        statement = select(Literature).where(Literature.title.ilike(f"%{title}%")).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def search_by_author(self, author: str, limit: int = 100) -> Sequence[Literature]:
        """Search literature by author (case-insensitive partial match)."""
        statement = select(Literature).where(Literature.authors.ilike(f"%{author}%")).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_year_range(self, start_year: int, end_year: int, limit: int = 100) -> Sequence[Literature]:
        """Get literature within a publication year range."""
        statement = select(Literature).where(
            Literature.publication_year >= start_year,
            Literature.publication_year <= end_year
        ).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def search(self, query: str, limit: int = 100) -> Sequence[Literature]:
        """Search literature across multiple fields."""
        statement = select(Literature).where(
            or_(
                Literature.title.ilike(f"%{query}%"),
                Literature.authors.ilike(f"%{query}%"),
                Literature.abstract.ilike(f"%{query}%"),
                Literature.keywords.ilike(f"%{query}%")
            )
        ).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
