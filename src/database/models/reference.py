from typing import Optional, List, TYPE_CHECKING
from sqlmodel import Field, Relationship
from src.database.models.base import BaseModel

if TYPE_CHECKING:
    from src.database.models.associations import LiteratureReference


class Reference(BaseModel, table=True):
    """Reference model for citations and bibliographic entries."""
    
    __tablename__ = "references"
    
    title: str = Field(nullable=False, index=True)
    authors: Optional[str] = Field(default=None, nullable=True)
    publication_year: Optional[int] = Field(default=None, nullable=True, index=True)
    publication_venue: Optional[str] = Field(default=None, nullable=True, index=True)
    doi: Optional[str] = Field(default=None, nullable=True, unique=True, index=True)
    isbn: Optional[str] = Field(default=None, nullable=True, index=True)
    url: Optional[str] = Field(default=None, nullable=True)
    citation_key: Optional[str] = Field(default=None, nullable=True, unique=True, index=True)
    bibtex: Optional[str] = Field(default=None, nullable=True)
    reference_type: Optional[str] = Field(default=None, nullable=True, index=True)
    metadata_: Optional[str] = Field(default=None, nullable=True, sa_column_kwargs={"name": "metadata"})
    
    # Relationships
    literature_links: List["LiteratureReference"] = Relationship(back_populates="reference")
