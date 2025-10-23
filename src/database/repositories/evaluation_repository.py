from typing import Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.database.models.evaluation import Evaluation
from src.database.repositories.base import BaseRepository


class EvaluationRepository(BaseRepository[Evaluation]):
    """Repository for Evaluation model operations."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Evaluation, session)
    
    async def get_by_session_id(self, session_id: int, limit: int = 100, offset: int = 0) -> Sequence[Evaluation]:
        """Get all evaluations for a session."""
        statement = select(Evaluation).where(Evaluation.session_id == session_id).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_type(self, evaluation_type: str, limit: int = 100, offset: int = 0) -> Sequence[Evaluation]:
        """Get all evaluations by type."""
        statement = select(Evaluation).where(Evaluation.evaluation_type == evaluation_type).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_target(self, target_id: int, target_type: str) -> Sequence[Evaluation]:
        """Get all evaluations for a specific target."""
        statement = select(Evaluation).where(
            Evaluation.target_id == target_id,
            Evaluation.target_type == target_type
        )
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_evaluator(self, evaluator: str, limit: int = 100, offset: int = 0) -> Sequence[Evaluation]:
        """Get all evaluations by evaluator."""
        statement = select(Evaluation).where(Evaluation.evaluator == evaluator).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_score_range(self, min_score: float, max_score: float, limit: int = 100) -> Sequence[Evaluation]:
        """Get evaluations within a score range."""
        statement = select(Evaluation).where(
            Evaluation.score >= min_score,
            Evaluation.score <= max_score
        ).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()
