from typing import Optional, List, TYPE_CHECKING
from sqlmodel import Field, Relationship
from src.database.models.base import BaseModel

if TYPE_CHECKING:
    from src.database.models.session import Session
    from src.database.models.review import Review
    from src.database.models.associations import ProposalLiterature


class Proposal(BaseModel, table=True):
    """Proposal model representing research proposals or hypotheses."""
    
    __tablename__ = "proposals"
    
    title: str = Field(nullable=False, index=True)
    description: Optional[str] = Field(default=None, nullable=True)
    content: Optional[str] = Field(default=None, nullable=True)
    status: str = Field(default="draft", nullable=False, index=True)
    author: Optional[str] = Field(default=None, nullable=True, index=True)
    category: Optional[str] = Field(default=None, nullable=True, index=True)
    priority: Optional[int] = Field(default=0, nullable=True, index=True)
    metadata_: Optional[str] = Field(default=None, nullable=True, sa_column_kwargs={"name": "metadata"})
    
    # Foreign keys
    session_id: Optional[int] = Field(default=None, foreign_key="sessions.id", nullable=True, index=True)
    
    # Relationships
    session: Optional["Session"] = Relationship(back_populates="proposals")
    reviews: List["Review"] = Relationship(back_populates="proposal")
    literature_links: List["ProposalLiterature"] = Relationship(back_populates="proposal")
