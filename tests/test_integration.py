"""
Integration tests for arXiv API.

These tests make real API calls to arXiv and are marked with pytest.mark.integration.
Run with: pytest -m integration
Skip with: pytest -m "not integration"
"""

import pytest
from arxiv_query import ArxivClient, QueryBuilder


@pytest.mark.integration
@pytest.mark.asyncio
async def test_real_api_basic_search():
    """Test real API call with basic search."""
    async with ArxivClient() as client:
        records, metrics = await client.search(
            title="electron",
            max_results=5
        )
        
        assert len(records) > 0
        assert metrics.total_results > 0
        assert not metrics.has_errors()
        assert metrics.request_duration_ms > 0
        
        for record in records:
            assert record.id
            assert record.title
            assert len(record.authors) > 0
            assert record.published


@pytest.mark.integration
@pytest.mark.asyncio
async def test_real_api_fielded_search():
    """Test real API call with multiple search fields."""
    async with ArxivClient() as client:
        builder = QueryBuilder()
        builder.with_category("cs.AI").with_pagination(start=0, max_results=3)
        
        records, metrics = await client.query(builder)
        
        assert len(records) > 0
        assert all("cs.AI" in record.categories for record in records)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_real_api_pagination():
    """Test real API call with pagination."""
    async with ArxivClient() as client:
        builder1 = QueryBuilder()
        builder1.with_category("quant-ph").with_pagination(start=0, max_results=10)
        
        records1, metrics1 = await client.query(builder1)
        
        builder2 = QueryBuilder()
        builder2.with_category("quant-ph").with_pagination(start=10, max_results=10)
        
        records2, metrics2 = await client.query(builder2)
        
        assert len(records1) > 0
        assert len(records2) > 0
        
        ids1 = {r.id for r in records1}
        ids2 = {r.id for r in records2}
        assert ids1.isdisjoint(ids2)
