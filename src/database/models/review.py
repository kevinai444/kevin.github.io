from typing import Optional, List, TYPE_CHECKING
from sqlmodel import Field, Relationship
from src.database.models.base import BaseModel

if TYPE_CHECKING:
    from src.database.models.proposal import Proposal
    from src.database.models.associations import ReviewLiterature


class Review(BaseModel, table=True):
    """Review model for peer reviews and assessments of proposals."""
    
    __tablename__ = "reviews"
    
    title: str = Field(nullable=False, index=True)
    content: Optional[str] = Field(default=None, nullable=True)
    rating: Optional[float] = Field(default=None, nullable=True, index=True)
    reviewer: Optional[str] = Field(default=None, nullable=True, index=True)
    status: str = Field(default="pending", nullable=False, index=True)
    review_type: Optional[str] = Field(default=None, nullable=True, index=True)
    recommendations: Optional[str] = Field(default=None, nullable=True)
    metadata_: Optional[str] = Field(default=None, nullable=True, sa_column_kwargs={"name": "metadata"})
    
    # Foreign keys
    proposal_id: Optional[int] = Field(default=None, foreign_key="proposals.id", nullable=True, index=True)
    
    # Relationships
    proposal: Optional["Proposal"] = Relationship(back_populates="reviews")
    literature_links: List["ReviewLiterature"] = Relationship(back_populates="review")
