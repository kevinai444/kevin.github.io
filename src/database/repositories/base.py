from typing import Generic, TypeVar, Type, Optional, List, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlmodel import SQLModel
from datetime import datetime, timezone

ModelType = TypeVar("ModelType", bound=SQLModel)


class BaseRepository(Generic[ModelType]):
    """Base repository class with common CRUD operations."""
    
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session
    
    async def create(self, obj: ModelType) -> ModelType:
        """Create a new record."""
        self.session.add(obj)
        await self.session.flush()
        await self.session.refresh(obj)
        return obj
    
    async def get_by_id(self, id: int) -> Optional[ModelType]:
        """Get a record by ID."""
        statement = select(self.model).where(self.model.id == id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
    
    async def get_all(self, limit: int = 100, offset: int = 0) -> Sequence[ModelType]:
        """Get all records with pagination."""
        statement = select(self.model).limit(limit).offset(offset)
        result = await self.session.execute(statement)
        return result.scalars().all()
    
    async def update(self, id: int, data: dict) -> Optional[ModelType]:
        """Update a record by ID."""
        obj = await self.get_by_id(id)
        if obj is None:
            return None
        
        for key, value in data.items():
            if hasattr(obj, key):
                setattr(obj, key, value)
        
        if hasattr(obj, "updated_at"):
            obj.updated_at = datetime.now(timezone.utc)
        
        await self.session.flush()
        await self.session.refresh(obj)
        return obj
    
    async def delete(self, id: int) -> bool:
        """Delete a record by ID."""
        statement = delete(self.model).where(self.model.id == id)
        result = await self.session.execute(statement)
        await self.session.flush()
        return result.rowcount > 0
    
    async def count(self) -> int:
        """Count total records."""
        from sqlalchemy import func
        statement = select(func.count()).select_from(self.model)
        result = await self.session.execute(statement)
        return result.scalar_one()
