from datetime import datetime, timezone
from typing import Optional
from sqlmodel import Field, SQLModel


def _utcnow():
    """Get current UTC time in a timezone-aware manner."""
    return datetime.now(timezone.utc)


class BaseModel(SQLModel):
    """Base model with common fields for all entities."""
    
    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    created_at: datetime = Field(default_factory=_utcnow, nullable=False, index=True)
    updated_at: datetime = Field(default_factory=_utcnow, nullable=False, index=True)
    
    class Config:
        """Pydantic configuration."""
        from_attributes = True
