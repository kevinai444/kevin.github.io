from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class LiteratureRecord:
    """Unified literature schema for arXiv metadata."""
    
    id: str
    title: str
    abstract: str
    authors: List[str]
    categories: List[str]
    published: datetime
    updated: datetime
    pdf_url: Optional[str] = None
    doi: Optional[str] = None
    journal_ref: Optional[str] = None
    comment: Optional[str] = None
    primary_category: Optional[str] = None
    
    def __post_init__(self):
        if not self.authors:
            self.authors = []
        if not self.categories:
            self.categories = []


@dataclass
class ArxivMetrics:
    """Metrics and error tracking for arXiv API calls."""
    
    total_results: int = 0
    results_returned: int = 0
    start_index: int = 0
    request_duration_ms: float = 0.0
    retry_count: int = 0
    errors: List[str] = field(default_factory=list)
    
    def add_error(self, error: str):
        """Add an error message to the metrics."""
        self.errors.append(error)
    
    def has_errors(self) -> bool:
        """Check if any errors were recorded."""
        return len(self.errors) > 0
