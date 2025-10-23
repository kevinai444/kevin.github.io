import pytest
import aiohttp
from aioresponses import aioresponses
from arxiv_query.client import ArxivClient
from arxiv_query.query_builder import QueryBuilder
from tests.fixtures import (
    SAMPLE_ARXIV_RESPONSE,
    EMPTY_ARXIV_RESPONSE,
    PAGINATED_ARXIV_RESPONSE,
)


class TestArxivClient:
    """Tests for ArxivClient functionality."""
    
    @pytest.mark.asyncio
    async def test_basic_query(self):
        """Test basic query execution."""
        client = ArxivClient()
        builder = QueryBuilder().with_title("quantum")
        
        with aioresponses() as m:
            m.get(
                "http://export.arxiv.org/api/query?search_query=ti%3Aquantum&start=0&max_results=10",
                status=200,
                body=SAMPLE_ARXIV_RESPONSE,
            )
            
            records, metrics = await client.query(builder)
            
            assert len(records) == 2
            assert metrics.total_results == 2000
            assert not metrics.has_errors()
            assert metrics.request_duration_ms > 0
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_context_manager(self):
        """Test client works with async context manager."""
        builder = QueryBuilder().with_title("test")
        
        with aioresponses() as m:
            m.get(
                "http://export.arxiv.org/api/query?search_query=ti%3Atest&start=0&max_results=10",
                status=200,
                body=SAMPLE_ARXIV_RESPONSE,
            )
            
            async with ArxivClient() as client:
                records, metrics = await client.query(builder)
                assert len(records) == 2
    
    @pytest.mark.asyncio
    async def test_search_convenience_method(self):
        """Test the convenience search method."""
        client = ArxivClient()
        
        with aioresponses() as m:
            m.get(
                "http://export.arxiv.org/api/query?search_query=ti%3Aquantum%2BAND%2Bau%3AEinstein&start=0&max_results=20",
                status=200,
                body=SAMPLE_ARXIV_RESPONSE,
            )
            
            records, metrics = await client.search(
                title="quantum",
                author="Einstein",
                max_results=20,
            )
            
            assert len(records) == 2
            assert not metrics.has_errors()
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_empty_results(self):
        """Test handling of empty results."""
        client = ArxivClient()
        builder = QueryBuilder().with_title("nonexistent")
        
        with aioresponses() as m:
            m.get(
                "http://export.arxiv.org/api/query?search_query=ti%3Anonexistent&start=0&max_results=10",
                status=200,
                body=EMPTY_ARXIV_RESPONSE,
            )
            
            records, metrics = await client.query(builder)
            
            assert len(records) == 0
            assert metrics.total_results == 0
            assert not metrics.has_errors()
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_pagination(self):
        """Test pagination behavior."""
        client = ArxivClient()
        builder = QueryBuilder().with_pagination(start=50, max_results=100)
        
        with aioresponses() as m:
            m.get(
                "http://export.arxiv.org/api/query?search_query=all%3A%2A&start=50&max_results=100",
                status=200,
                body=PAGINATED_ARXIV_RESPONSE,
            )
            
            records, metrics = await client.query(builder)
            
            assert len(records) == 1
            assert metrics.start_index == 50
            assert metrics.results_returned == 100
            assert metrics.total_results == 500
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_http_error_handling(self):
        """Test handling of HTTP errors."""
        client = ArxivClient()
        builder = QueryBuilder().with_title("test")
        
        with aioresponses() as m:
            m.get(
                "http://export.arxiv.org/api/query?search_query=ti%3Atest&start=0&max_results=10",
                status=500,
                body="Internal Server Error",
            )
            
            records, metrics = await client.query(builder)
            
            assert len(records) == 0
            assert metrics.has_errors()
            assert len(metrics.errors) > 0
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_timeout_handling(self):
        """Test handling of timeout errors."""
        client = ArxivClient(timeout=0.001)
        builder = QueryBuilder().with_title("test")
        
        with aioresponses() as m:
            m.get(
                "http://export.arxiv.org/api/query?search_query=ti%3Atest&start=0&max_results=10",
                exception=TimeoutError("Request timeout"),
            )
            
            records, metrics = await client.query(builder)
            
            assert len(records) == 0
            assert metrics.has_errors()
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_retry_on_failure(self):
        """Test retry behavior on transient failures."""
        client = ArxivClient()
        builder = QueryBuilder().with_title("test")
        
        url = "http://export.arxiv.org/api/query?search_query=ti%3Atest&start=0&max_results=10"
        
        with aioresponses() as m:
            m.get(url, status=500)
            m.get(url, status=500)
            m.get(url, status=200, body=SAMPLE_ARXIV_RESPONSE)
            
            records, metrics = await client.query(builder)
            
            assert len(records) == 2
            assert not metrics.has_errors()
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_multiple_queries(self):
        """Test executing multiple queries with same client."""
        client = ArxivClient()
        
        with aioresponses() as m:
            m.get(
                "http://export.arxiv.org/api/query?search_query=ti%3Aquantum&start=0&max_results=10",
                status=200,
                body=SAMPLE_ARXIV_RESPONSE,
            )
            m.get(
                "http://export.arxiv.org/api/query?search_query=ti%3Aphysics&start=0&max_results=10",
                status=200,
                body=EMPTY_ARXIV_RESPONSE,
            )
            
            records1, metrics1 = await client.search(title="quantum")
            assert len(records1) == 2
            
            records2, metrics2 = await client.search(title="physics")
            assert len(records2) == 0
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_metrics_tracking(self):
        """Test that metrics are properly tracked."""
        client = ArxivClient()
        builder = QueryBuilder().with_title("test")
        
        with aioresponses() as m:
            m.get(
                "http://export.arxiv.org/api/query?search_query=ti%3Atest&start=0&max_results=10",
                status=200,
                body=SAMPLE_ARXIV_RESPONSE,
            )
            
            records, metrics = await client.query(builder)
            
            assert metrics.request_duration_ms > 0
            assert metrics.total_results == 2000
            assert metrics.results_returned == 2
            assert metrics.start_index == 0
        
        await client.close()
