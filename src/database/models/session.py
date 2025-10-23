from typing import Optional, List, TYPE_CHECKING
from sqlmodel import Field, Relationship
from src.database.models.base import BaseModel

if TYPE_CHECKING:
    from src.database.models.literature import Literature
    from src.database.models.evaluation import Evaluation
    from src.database.models.proposal import Proposal


class Session(BaseModel, table=True):
    """Research session model representing a research or review session."""
    
    __tablename__ = "sessions"
    
    name: str = Field(nullable=False, index=True)
    description: Optional[str] = Field(default=None, nullable=True)
    status: str = Field(default="active", nullable=False, index=True)
    user_id: Optional[str] = Field(default=None, nullable=True, index=True)
    metadata_: Optional[str] = Field(default=None, nullable=True, sa_column_kwargs={"name": "metadata"})
    
    # Relationships
    literature: List["Literature"] = Relationship(back_populates="session")
    evaluations: List["Evaluation"] = Relationship(back_populates="session")
    proposals: List["Proposal"] = Relationship(back_populates="session")
