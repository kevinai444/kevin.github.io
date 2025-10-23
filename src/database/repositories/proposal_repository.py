from typing import Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.database.models.proposal import Proposal
from src.database.repositories.base import BaseRepository


class ProposalRepository(BaseRepository[Proposal]):
    """Repository for Proposal model operations."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Proposal, session)
    
    async def get_by_session_id(self, session_id: int, limit: int = 100, offset: int = 0) -> Sequence[Proposal]:
        """Get all proposals for a session."""
        statement = select(Proposal).where(Proposal.session_id == session_id).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_status(self, status: str, limit: int = 100, offset: int = 0) -> Sequence[Proposal]:
        """Get all proposals by status."""
        statement = select(Proposal).where(Proposal.status == status).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_author(self, author: str, limit: int = 100, offset: int = 0) -> Sequence[Proposal]:
        """Get all proposals by author."""
        statement = select(Proposal).where(Proposal.author == author).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_category(self, category: str, limit: int = 100, offset: int = 0) -> Sequence[Proposal]:
        """Get all proposals by category."""
        statement = select(Proposal).where(Proposal.category == category).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_priority(self, min_priority: int, limit: int = 100) -> Sequence[Proposal]:
        """Get proposals with priority greater than or equal to min_priority."""
        statement = select(Proposal).where(Proposal.priority >= min_priority).order_by(Proposal.priority.desc()).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def search_by_title(self, title: str, limit: int = 100) -> Sequence[Proposal]:
        """Search proposals by title (case-insensitive partial match)."""
        statement = select(Proposal).where(Proposal.title.ilike(f"%{title}%")).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
