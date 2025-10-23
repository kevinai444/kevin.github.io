from typing import Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.database.models.session import Session
from src.database.repositories.base import BaseRepository


class SessionRepository(BaseRepository[Session]):
    """Repository for Session model operations."""
    
    def __init__(self, session: AsyncSession):
        super().__init__(Session, session)
    
    async def get_by_name(self, name: str) -> Optional[Session]:
        """Get a session by name."""
        statement = select(Session).where(Session.name == name)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
    
    async def get_by_user_id(self, user_id: str, limit: int = 100, offset: int = 0) -> Sequence[Session]:
        """Get all sessions for a user."""
        statement = select(Session).where(Session.user_id == user_id).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def get_by_status(self, status: str, limit: int = 100, offset: int = 0) -> Sequence[Session]:
        """Get all sessions by status."""
        statement = select(Session).where(Session.status == status).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
