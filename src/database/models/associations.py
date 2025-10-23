from typing import Optional, TYPE_CHECKING
from sqlmodel import Field, Relationship
from src.database.models.base import BaseModel

if TYPE_CHECKING:
    from src.database.models.literature import Literature
    from src.database.models.reference import Reference
    from src.database.models.proposal import Proposal
    from src.database.models.review import Review


class LiteratureReference(BaseModel, table=True):
    """Association table linking literature to their references."""
    
    __tablename__ = "literature_references"
    
    literature_id: int = Field(foreign_key="literature.id", nullable=False, index=True)
    reference_id: int = Field(foreign_key="references.id", nullable=False, index=True)
    context: Optional[str] = Field(default=None, nullable=True)
    page_number: Optional[str] = Field(default=None, nullable=True)
    
    # Relationships
    literature: "Literature" = Relationship(back_populates="references_links")
    reference: "Reference" = Relationship(back_populates="literature_links")


class ProposalLiterature(BaseModel, table=True):
    """Association table linking proposals to literature."""
    
    __tablename__ = "proposal_literature"
    
    proposal_id: int = Field(foreign_key="proposals.id", nullable=False, index=True)
    literature_id: int = Field(foreign_key="literature.id", nullable=False, index=True)
    relevance_score: Optional[float] = Field(default=None, nullable=True)
    notes: Optional[str] = Field(default=None, nullable=True)
    
    # Relationships
    proposal: "Proposal" = Relationship(back_populates="literature_links")
    literature: "Literature" = Relationship(back_populates="proposal_links")


class ReviewLiterature(BaseModel, table=True):
    """Association table linking reviews to literature."""
    
    __tablename__ = "review_literature"
    
    review_id: int = Field(foreign_key="reviews.id", nullable=False, index=True)
    literature_id: int = Field(foreign_key="literature.id", nullable=False, index=True)
    cited_context: Optional[str] = Field(default=None, nullable=True)
    importance: Optional[str] = Field(default=None, nullable=True)
    
    # Relationships
    review: "Review" = Relationship(back_populates="literature_links")
    literature: "Literature" = Relationship(back_populates="review_links")
