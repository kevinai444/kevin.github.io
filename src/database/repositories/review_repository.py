from typing import Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.database.models.review import Review
from src.database.repositories.base import BaseRepository


class ReviewRepository(BaseRepository[Review]):
    """Repository for Review model operations."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Review, session)
    
    async def get_by_proposal_id(self, proposal_id: int, limit: int = 100, offset: int = 0) -> Sequence[Review]:
        """Get all reviews for a proposal."""
        statement = select(Review).where(Review.proposal_id == proposal_id).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_reviewer(self, reviewer: str, limit: int = 100, offset: int = 0) -> Sequence[Review]:
        """Get all reviews by reviewer."""
        statement = select(Review).where(Review.reviewer == reviewer).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_status(self, status: str, limit: int = 100, offset: int = 0) -> Sequence[Review]:
        """Get all reviews by status."""
        statement = select(Review).where(Review.status == status).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_type(self, review_type: str, limit: int = 100, offset: int = 0) -> Sequence[Review]:
        """Get all reviews by type."""
        statement = select(Review).where(Review.review_type == review_type).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_rating_range(self, min_rating: float, max_rating: float, limit: int = 100) -> Sequence[Review]:
        """Get reviews within a rating range."""
        statement = select(Review).where(
            Review.rating >= min_rating,
            Review.rating <= max_rating
        ).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
