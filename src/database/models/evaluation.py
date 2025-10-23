from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, Relationship
from src.database.models.base import BaseModel

if TYPE_CHECKING:
    from src.database.models.session import Session


class Evaluation(BaseModel, table=True):
    """Evaluation model for assessing research quality and relevance."""
    
    __tablename__ = "evaluations"
    
    title: str = Field(nullable=False, index=True)
    description: Optional[str] = Field(default=None, nullable=True)
    evaluation_type: str = Field(nullable=False, index=True)
    score: Optional[float] = Field(default=None, nullable=True, index=True)
    criteria: Optional[str] = Field(default=None, nullable=True)
    result: Optional[str] = Field(default=None, nullable=True)
    evaluator: Optional[str] = Field(default=None, nullable=True, index=True)
    target_id: Optional[int] = Field(default=None, nullable=True, index=True)
    target_type: Optional[str] = Field(default=None, nullable=True, index=True)
    metadata_: Optional[str] = Field(default=None, nullable=True, sa_column_kwargs={"name": "metadata"})
    
    # Foreign keys
    session_id: Optional[int] = Field(default=None, foreign_key="sessions.id", nullable=True, index=True)
    
    # Relationships
    session: Optional["Session"] = Relationship(back_populates="evaluations")
