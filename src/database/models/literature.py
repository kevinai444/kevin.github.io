from typing import Optional, List, TYPE_CHECKING
from sqlmodel import Field, Relationship
from src.database.models.base import BaseModel

if TYPE_CHECKING:
    from src.database.models.session import Session
    from src.database.models.reference import Reference
    from src.database.models.review import Review
    from src.database.models.proposal import Proposal
    from src.database.models.associations import LiteratureReference, ProposalLiterature, ReviewLiterature


class Literature(BaseModel, table=True):
    """Literature model representing research papers, articles, or documents."""
    
    __tablename__ = "literature"
    
    title: str = Field(nullable=False, index=True)
    authors: Optional[str] = Field(default=None, nullable=True)
    abstract: Optional[str] = Field(default=None, nullable=True)
    publication_year: Optional[int] = Field(default=None, nullable=True, index=True)
    publication_venue: Optional[str] = Field(default=None, nullable=True, index=True)
    doi: Optional[str] = Field(default=None, nullable=True, unique=True, index=True)
    url: Optional[str] = Field(default=None, nullable=True)
    pdf_path: Optional[str] = Field(default=None, nullable=True)
    keywords: Optional[str] = Field(default=None, nullable=True)
    citation_count: Optional[int] = Field(default=0, nullable=True)
    source: Optional[str] = Field(default=None, nullable=True, index=True)
    metadata_: Optional[str] = Field(default=None, nullable=True, sa_column_kwargs={"name": "metadata"})
    
    # Foreign keys
    session_id: Optional[int] = Field(default=None, foreign_key="sessions.id", nullable=True, index=True)
    
    # Relationships
    session: Optional["Session"] = Relationship(back_populates="literature")
    references_links: List["LiteratureReference"] = Relationship(back_populates="literature")
    proposal_links: List["ProposalLiterature"] = Relationship(back_populates="literature")
    review_links: List["ReviewLiterature"] = Relationship(back_populates="literature")
