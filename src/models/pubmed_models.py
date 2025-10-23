from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class Author(BaseModel):
    last_name: str
    fore_name: Optional[str] = None
    initials: Optional[str] = None
    affiliation: Optional[str] = None


class MeshTerm(BaseModel):
    descriptor_name: str
    qualifier_name: Optional[str] = None
    major_topic: bool = False


class ArticleMetadata(BaseModel):
    pmid: str
    title: str
    abstract: Optional[str] = None
    authors: List[Author] = Field(default_factory=list)
    journal: Optional[str] = None
    journal_iso: Optional[str] = None
    pub_date: Optional[str] = None
    doi: Optional[str] = None
    pmc_id: Optional[str] = None
    mesh_terms: List[MeshTerm] = Field(default_factory=list)
    article_type: List[str] = Field(default_factory=list)
    language: Optional[str] = None
    country: Optional[str] = None
    issn: Optional[str] = None
    volume: Optional[str] = None
    issue: Optional[str] = None
    pages: Optional[str] = None


class ESearchResult(BaseModel):
    count: int
    ret_max: int
    ret_start: int
    query_translation: Optional[str] = None
    pmids: List[str] = Field(default_factory=list)
    web_env: Optional[str] = None
    query_key: Optional[str] = None


class QueryBuilder:
    def __init__(self):
        self.terms: List[str] = []
    
    def add_term(self, term: str, field: Optional[str] = None) -> 'QueryBuilder':
        if field:
            self.terms.append(f"{term}[{field}]")
        else:
            self.terms.append(term)
        return self
    
    def add_and(self, term: str, field: Optional[str] = None) -> 'QueryBuilder':
        if self.terms:
            if field:
                self.terms.append(f"AND {term}[{field}]")
            else:
                self.terms.append(f"AND {term}")
        else:
            self.add_term(term, field)
        return self
    
    def add_or(self, term: str, field: Optional[str] = None) -> 'QueryBuilder':
        if self.terms:
            if field:
                self.terms.append(f"OR {term}[{field}]")
            else:
                self.terms.append(f"OR {term}")
        else:
            self.add_term(term, field)
        return self
    
    def add_not(self, term: str, field: Optional[str] = None) -> 'QueryBuilder':
        if self.terms:
            if field:
                self.terms.append(f"NOT {term}[{field}]")
            else:
                self.terms.append(f"NOT {term}")
        return self
    
    def build(self) -> str:
        return " ".join(self.terms)


class RateLimiterStats(BaseModel):
    total_requests: int = 0
    allowed_requests: int = 0
    throttled_requests: int = 0
    queue_size: int = 0
    available_tokens: float = 0.0
