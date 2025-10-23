from typing import List, Optional
from urllib.parse import urlencode


class QueryBuilder:
    """Builder for constructing arXiv API queries with fielded search support."""
    
    ARXIV_API_BASE = "http://export.arxiv.org/api/query"
    MAX_RESULTS_PER_CALL = 100
    
    def __init__(self):
        self._title: Optional[str] = None
        self._abstract: Optional[str] = None
        self._author: Optional[str] = None
        self._category: Optional[str] = None
        self._start: int = 0
        self._max_results: int = 10
    
    def with_title(self, title: str) -> "QueryBuilder":
        """Add title field to search query."""
        self._title = title
        return self
    
    def with_abstract(self, abstract: str) -> "QueryBuilder":
        """Add abstract field to search query."""
        self._abstract = abstract
        return self
    
    def with_author(self, author: str) -> "QueryBuilder":
        """Add author field to search query."""
        self._author = author
        return self
    
    def with_category(self, category: str) -> "QueryBuilder":
        """Add category field to search query."""
        self._category = category
        return self
    
    def with_pagination(self, start: int = 0, max_results: int = 10) -> "QueryBuilder":
        """Configure pagination parameters.
        
        Args:
            start: Starting index for results (0-based)
            max_results: Maximum number of results (capped at 100)
        """
        self._start = start
        self._max_results = min(max_results, self.MAX_RESULTS_PER_CALL)
        return self
    
    def build_search_query(self) -> str:
        """Build the search_query parameter from fielded search terms."""
        query_parts: List[str] = []
        
        if self._title:
            query_parts.append(f"ti:{self._escape_query(self._title)}")
        
        if self._abstract:
            query_parts.append(f"abs:{self._escape_query(self._abstract)}")
        
        if self._author:
            query_parts.append(f"au:{self._escape_query(self._author)}")
        
        if self._category:
            query_parts.append(f"cat:{self._escape_query(self._category)}")
        
        if not query_parts:
            return "all:*"
        
        return "+AND+".join(query_parts)
    
    def build_url(self) -> str:
        """Build the complete API URL with all parameters."""
        params = {
            "search_query": self.build_search_query(),
            "start": self._start,
            "max_results": self._max_results,
        }
        return f"{self.ARXIV_API_BASE}?{urlencode(params)}"
    
    @staticmethod
    def _escape_query(query: str) -> str:
        """Escape special characters in query terms."""
        query = query.strip()
        if " " in query:
            query = f'"{query}"'
        return query
    
    def reset(self) -> "QueryBuilder":
        """Reset all query parameters to defaults."""
        self._title = None
        self._abstract = None
        self._author = None
        self._category = None
        self._start = 0
        self._max_results = 10
        return self
