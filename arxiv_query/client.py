import time
from typing import List, Tuple

import aiohttp
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from arxiv_query.models import LiteratureRecord, ArxivMetrics
from arxiv_query.parser import ArxivXMLParser
from arxiv_query.query_builder import QueryBuilder


class ArxivClient:
    """Async HTTP client for arXiv API with retry/backoff."""
    
    DEFAULT_TIMEOUT = 30.0
    MAX_RETRIES = 3
    
    def __init__(self, timeout: float = DEFAULT_TIMEOUT):
        """Initialize the arXiv client.
        
        Args:
            timeout: HTTP request timeout in seconds
        """
        self.timeout = timeout
        self._session: aiohttp.ClientSession | None = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self._ensure_session()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()
    
    async def _ensure_session(self):
        """Ensure an aiohttp session exists."""
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            self._session = aiohttp.ClientSession(timeout=timeout)
    
    async def close(self):
        """Close the aiohttp session."""
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None
    
    async def query(
        self,
        query_builder: QueryBuilder,
    ) -> Tuple[List[LiteratureRecord], ArxivMetrics]:
        """Execute a query against the arXiv API.
        
        Args:
            query_builder: QueryBuilder instance with configured search parameters
            
        Returns:
            Tuple of (list of LiteratureRecord, ArxivMetrics)
        """
        await self._ensure_session()
        
        url = query_builder.build_url()
        start_time = time.time()
        
        try:
            xml_content = await self._fetch_with_retry(url)
            records, metrics = ArxivXMLParser.parse_response(xml_content)
            
            duration_ms = (time.time() - start_time) * 1000
            metrics.request_duration_ms = duration_ms
            
            return records, metrics
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            metrics = ArxivMetrics(request_duration_ms=duration_ms)
            metrics.add_error(f"Query failed: {str(e)}")
            return [], metrics
    
    @retry(
        stop=stop_after_attempt(MAX_RETRIES),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((aiohttp.ClientError, TimeoutError)),
        reraise=True,
    )
    async def _fetch_with_retry(self, url: str) -> str:
        """Fetch URL with exponential backoff retry.
        
        Args:
            url: URL to fetch
            
        Returns:
            Response text content
            
        Raises:
            aiohttp.ClientError: On HTTP errors after retries exhausted
            TimeoutError: On timeout after retries exhausted
        """
        if self._session is None:
            raise RuntimeError("Session not initialized")
        
        async with self._session.get(url) as response:
            response.raise_for_status()
            return await response.text()
    
    async def search(
        self,
        title: str | None = None,
        abstract: str | None = None,
        author: str | None = None,
        category: str | None = None,
        start: int = 0,
        max_results: int = 10,
    ) -> Tuple[List[LiteratureRecord], ArxivMetrics]:
        """Convenience method to search arXiv with fielded parameters.
        
        Args:
            title: Title search term
            abstract: Abstract search term
            author: Author search term
            category: Category search term
            start: Starting index for pagination
            max_results: Maximum results to return (capped at 100)
            
        Returns:
            Tuple of (list of LiteratureRecord, ArxivMetrics)
        """
        builder = QueryBuilder()
        
        if title:
            builder.with_title(title)
        if abstract:
            builder.with_abstract(abstract)
        if author:
            builder.with_author(author)
        if category:
            builder.with_category(category)
        
        builder.with_pagination(start=start, max_results=max_results)
        
        return await self.query(builder)
