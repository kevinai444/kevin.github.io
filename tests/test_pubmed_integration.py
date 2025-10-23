"""
Integration tests for PubMed E-utilities client.
These tests verify the full workflow including rate limiting.
"""

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from src.services.pubmed import AsyncRateLimiter, ESearchClient, EFetchClient


class TestPubMedIntegration:
    """Integration tests for complete PubMed workflow."""
    
    @pytest.mark.asyncio
    async def test_complete_search_and_fetch_workflow(self):
        """Test complete workflow: rate limiter -> search -> fetch."""
        limiter = AsyncRateLimiter(rate=10.0)
        
        esearch_client = ESearchClient(rate_limiter=limiter)
        efetch_client = EFetchClient(rate_limiter=limiter)
        
        search_xml = """<?xml version="1.0"?>
        <eSearchResult>
            <Count>2</Count>
            <RetMax>2</RetMax>
            <RetStart>0</RetStart>
            <IdList>
                <Id>12345678</Id>
                <Id>87654321</Id>
            </IdList>
        </eSearchResult>
        """
        
        fetch_xml = """<?xml version="1.0"?>
        <PubmedArticleSet>
            <PubmedArticle>
                <MedlineCitation>
                    <PMID>12345678</PMID>
                    <Article>
                        <ArticleTitle>Test Article</ArticleTitle>
                        <Journal><Title>Test Journal</Title></Journal>
                    </Article>
                </MedlineCitation>
            </PubmedArticle>
            <PubmedArticle>
                <MedlineCitation>
                    <PMID>87654321</PMID>
                    <Article>
                        <ArticleTitle>Another Test</ArticleTitle>
                        <Journal><Title>Another Journal</Title></Journal>
                    </Article>
                </MedlineCitation>
            </PubmedArticle>
        </PubmedArticleSet>
        """
        
        with patch('aiohttp.ClientSession') as mock_session:
            mock_search_response = AsyncMock()
            mock_search_response.status = 200
            mock_search_response.text = AsyncMock(return_value=search_xml)
            mock_search_response.raise_for_status = MagicMock()
            
            mock_fetch_response = AsyncMock()
            mock_fetch_response.status = 200
            mock_fetch_response.text = AsyncMock(return_value=fetch_xml)
            mock_fetch_response.raise_for_status = MagicMock()
            
            mock_session_instance = MagicMock()
            
            call_count = [0]
            
            def get_mock(*args, **kwargs):
                mock_context = AsyncMock()
                if call_count[0] == 0:
                    mock_context.__aenter__.return_value = mock_search_response
                else:
                    mock_context.__aenter__.return_value = mock_fetch_response
                mock_context.__aexit__.return_value = None
                call_count[0] += 1
                return mock_context
            
            mock_session_instance.get = get_mock
            mock_session_instance.__aenter__.return_value = mock_session_instance
            mock_session_instance.__aexit__.return_value = None
            
            mock_session.return_value = mock_session_instance
            
            search_result = await esearch_client.search("test query", retmax=2)
            
            assert search_result.count == 2
            assert len(search_result.pmids) == 2
            
            articles = await efetch_client.fetch(search_result.pmids)
            
            assert len(articles) == 2
            assert articles[0].pmid == "12345678"
            assert articles[0].title == "Test Article"
            assert articles[1].pmid == "87654321"
            assert articles[1].title == "Another Test"
            
            stats = limiter.get_stats()
            assert stats.total_requests == 2
            assert stats.allowed_requests == 2
    
    @pytest.mark.asyncio
    async def test_query_builder_with_search(self):
        """Test query builder integration with search."""
        limiter = AsyncRateLimiter(rate=10.0)
        client = ESearchClient(rate_limiter=limiter)
        
        builder = client.create_query_builder()
        query = (builder
                 .add_term("cancer", field="Title")
                 .add_and("therapy")
                 .add_not("review", field="Publication Type")
                 .build())
        
        expected = "cancer[Title] AND therapy NOT review[Publication Type]"
        assert query == expected
        
        search_xml = """<?xml version="1.0"?>
        <eSearchResult>
            <Count>100</Count>
            <RetMax>10</RetMax>
            <RetStart>0</RetStart>
            <IdList>
                <Id>12345678</Id>
            </IdList>
        </eSearchResult>
        """
        
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.text = AsyncMock(return_value=search_xml)
            mock_response.raise_for_status = MagicMock()
            
            mock_context = AsyncMock()
            mock_context.__aenter__.return_value = mock_response
            mock_context.__aexit__.return_value = None
            
            mock_session_instance = MagicMock()
            mock_session_instance.get.return_value = mock_context
            mock_session_instance.__aenter__.return_value = mock_session_instance
            mock_session_instance.__aexit__.return_value = None
            
            mock_session.return_value = mock_session_instance
            
            result = await client.search(query, retmax=10)
            
            assert result.count == 100
            assert len(result.pmids) == 1
    
    @pytest.mark.asyncio
    async def test_rate_limiting_across_multiple_requests(self):
        """Test that rate limiter works across multiple requests."""
        limiter = AsyncRateLimiter(rate=5.0, burst=5)
        client = ESearchClient(rate_limiter=limiter)
        
        search_xml = """<?xml version="1.0"?>
        <eSearchResult>
            <Count>1</Count>
            <RetMax>1</RetMax>
            <RetStart>0</RetStart>
            <IdList><Id>12345678</Id></IdList>
        </eSearchResult>
        """
        
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.text = AsyncMock(return_value=search_xml)
            mock_response.raise_for_status = MagicMock()
            
            mock_context = AsyncMock()
            mock_context.__aenter__.return_value = mock_response
            mock_context.__aexit__.return_value = None
            
            mock_session_instance = MagicMock()
            mock_session_instance.get.return_value = mock_context
            mock_session_instance.__aenter__.return_value = mock_session_instance
            mock_session_instance.__aexit__.return_value = None
            
            mock_session.return_value = mock_session_instance
            
            for _ in range(7):
                await client.search("test", retmax=1)
            
            stats = limiter.get_stats()
            assert stats.total_requests == 7
            assert stats.allowed_requests == 7
            assert stats.throttled_requests >= 2
