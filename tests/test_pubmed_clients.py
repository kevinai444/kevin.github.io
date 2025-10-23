import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from src.services.pubmed.esearch_client import ESearchClient
from src.services.pubmed.efetch_client import EFetchClient
from src.services.pubmed.rate_limiter import AsyncRateLimiter
from src.models.pubmed_models import QueryBuilder, ESearchResult, ArticleMetadata


class TestQueryBuilder:
    """Test suite for QueryBuilder."""
    
    def test_simple_query(self):
        """Test building a simple query."""
        builder = QueryBuilder()
        query = builder.add_term("cancer").build()
        assert query == "cancer"
    
    def test_query_with_field(self):
        """Test query with field specification."""
        builder = QueryBuilder()
        query = builder.add_term("cancer", field="Title").build()
        assert query == "cancer[Title]"
    
    def test_and_operator(self):
        """Test AND boolean operator."""
        builder = QueryBuilder()
        query = (builder
                 .add_term("cancer")
                 .add_and("treatment")
                 .build())
        assert query == "cancer AND treatment"
    
    def test_or_operator(self):
        """Test OR boolean operator."""
        builder = QueryBuilder()
        query = (builder
                 .add_term("cancer")
                 .add_or("tumor")
                 .build())
        assert query == "cancer OR tumor"
    
    def test_not_operator(self):
        """Test NOT boolean operator."""
        builder = QueryBuilder()
        query = (builder
                 .add_term("cancer")
                 .add_not("review")
                 .build())
        assert query == "cancer NOT review"
    
    def test_complex_query(self):
        """Test complex query with multiple operators and fields."""
        builder = QueryBuilder()
        query = (builder
                 .add_term("deep learning", field="Title")
                 .add_and("medical imaging", field="Abstract")
                 .add_or("radiology", field="MeSH Terms")
                 .add_not("review", field="Publication Type")
                 .build())
        expected = (
            "deep learning[Title] AND medical imaging[Abstract] "
            "OR radiology[MeSH Terms] NOT review[Publication Type]"
        )
        assert query == expected


class TestESearchClient:
    """Test suite for ESearchClient."""
    
    @pytest.mark.asyncio
    async def test_create_query_builder(self):
        """Test creating a query builder."""
        client = ESearchClient()
        builder = client.create_query_builder()
        assert isinstance(builder, QueryBuilder)
    
    @pytest.mark.asyncio
    async def test_search_basic(self):
        """Test basic search functionality."""
        mock_response = """<?xml version="1.0"?>
        <eSearchResult>
            <Count>2</Count>
            <RetMax>2</RetMax>
            <RetStart>0</RetStart>
            <IdList>
                <Id>12345678</Id>
                <Id>87654321</Id>
            </IdList>
            <QueryTranslation>cancer[All Fields]</QueryTranslation>
        </eSearchResult>
        """
        
        client = ESearchClient()
        
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response_obj = AsyncMock()
            mock_response_obj.status = 200
            mock_response_obj.text = AsyncMock(return_value=mock_response)
            mock_response_obj.raise_for_status = MagicMock()
            
            mock_context = AsyncMock()
            mock_context.__aenter__.return_value = mock_response_obj
            mock_context.__aexit__.return_value = None
            
            mock_session_instance = MagicMock()
            mock_session_instance.get.return_value = mock_context
            mock_session_instance.__aenter__.return_value = mock_session_instance
            mock_session_instance.__aexit__.return_value = None
            
            mock_session.return_value = mock_session_instance
            
            result = await client.search("cancer", retmax=2)
            
            assert isinstance(result, ESearchResult)
            assert result.count == 2
            assert result.ret_max == 2
            assert len(result.pmids) == 2
            assert "12345678" in result.pmids
            assert "87654321" in result.pmids
    
    @pytest.mark.asyncio
    async def test_parse_esearch_response(self):
        """Test parsing ESearch XML response."""
        xml_data = """<?xml version="1.0"?>
        <eSearchResult>
            <Count>100</Count>
            <RetMax>20</RetMax>
            <RetStart>0</RetStart>
            <IdList>
                <Id>12345678</Id>
                <Id>87654321</Id>
            </IdList>
            <QueryTranslation>cancer[All Fields]</QueryTranslation>
            <WebEnv>test_webenv</WebEnv>
            <QueryKey>1</QueryKey>
        </eSearchResult>
        """
        
        client = ESearchClient()
        result = client._parse_esearch_response(xml_data)
        
        assert result.count == 100
        assert result.ret_max == 20
        assert result.ret_start == 0
        assert len(result.pmids) == 2
        assert result.query_translation == "cancer[All Fields]"
        assert result.web_env == "test_webenv"
        assert result.query_key == "1"
    
    @pytest.mark.asyncio
    async def test_search_with_rate_limiting(self):
        """Test that search uses rate limiter."""
        limiter = AsyncRateLimiter(rate=10.0)
        client = ESearchClient(rate_limiter=limiter)
        
        mock_response = """<?xml version="1.0"?>
        <eSearchResult>
            <Count>0</Count>
            <RetMax>0</RetMax>
            <RetStart>0</RetStart>
            <IdList></IdList>
        </eSearchResult>
        """
        
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response_obj = AsyncMock()
            mock_response_obj.status = 200
            mock_response_obj.text = AsyncMock(return_value=mock_response)
            mock_response_obj.raise_for_status = MagicMock()
            
            mock_context = AsyncMock()
            mock_context.__aenter__.return_value = mock_response_obj
            mock_context.__aexit__.return_value = None
            
            mock_session_instance = MagicMock()
            mock_session_instance.get.return_value = mock_context
            mock_session_instance.__aenter__.return_value = mock_session_instance
            mock_session_instance.__aexit__.return_value = None
            
            mock_session.return_value = mock_session_instance
            
            await client.search("test")
            
            stats = limiter.get_stats()
            assert stats.total_requests == 1


class TestEFetchClient:
    """Test suite for EFetchClient."""
    
    @pytest.mark.asyncio
    async def test_fetch_empty_list(self):
        """Test fetching with empty PMID list."""
        client = EFetchClient()
        result = await client.fetch([])
        assert result == []
    
    @pytest.mark.asyncio
    async def test_fetch_batch_size_validation(self):
        """Test that batch size validation works."""
        client = EFetchClient()
        
        with pytest.raises(ValueError, match="Batch size cannot exceed"):
            await client.fetch(["12345"], batch_size=300)
    
    @pytest.mark.asyncio
    async def test_parse_article_basic(self):
        """Test parsing a basic article."""
        xml_data = """<?xml version="1.0"?>
        <PubmedArticleSet>
            <PubmedArticle>
                <MedlineCitation>
                    <PMID>12345678</PMID>
                    <Article>
                        <ArticleTitle>Test Article Title</ArticleTitle>
                        <Abstract>
                            <AbstractText>Test abstract text.</AbstractText>
                        </Abstract>
                        <AuthorList>
                            <Author>
                                <LastName>Smith</LastName>
                                <ForeName>John</ForeName>
                                <Initials>J</Initials>
                            </Author>
                        </AuthorList>
                        <Journal>
                            <Title>Test Journal</Title>
                            <ISOAbbreviation>Test J</ISOAbbreviation>
                            <JournalIssue>
                                <Volume>10</Volume>
                                <Issue>2</Issue>
                                <PubDate>
                                    <Year>2023</Year>
                                    <Month>Jan</Month>
                                </PubDate>
                            </JournalIssue>
                        </Journal>
                        <PublicationType>Journal Article</PublicationType>
                        <Language>eng</Language>
                    </Article>
                    <MeshHeadingList>
                        <MeshHeading>
                            <DescriptorName MajorTopicYN="Y">Cancer</DescriptorName>
                        </MeshHeading>
                    </MeshHeadingList>
                </MedlineCitation>
                <PubmedData>
                    <ArticleIdList>
                        <ArticleId IdType="doi">10.1234/test.2023.001</ArticleId>
                        <ArticleId IdType="pmc">PMC12345</ArticleId>
                    </ArticleIdList>
                </PubmedData>
            </PubmedArticle>
        </PubmedArticleSet>
        """
        
        client = EFetchClient()
        articles = client._parse_efetch_response(xml_data)
        
        assert len(articles) == 1
        article = articles[0]
        
        assert article.pmid == "12345678"
        assert article.title == "Test Article Title"
        assert article.abstract == "Test abstract text."
        assert len(article.authors) == 1
        assert article.authors[0].last_name == "Smith"
        assert article.authors[0].fore_name == "John"
        assert article.journal == "Test Journal"
        assert article.journal_iso == "Test J"
        assert article.pub_date == "2023 Jan"
        assert article.doi == "10.1234/test.2023.001"
        assert article.pmc_id == "PMC12345"
        assert len(article.mesh_terms) == 1
        assert article.mesh_terms[0].descriptor_name == "Cancer"
        assert article.mesh_terms[0].major_topic is True
        assert "Journal Article" in article.article_type
        assert article.language == "eng"
    
    @pytest.mark.asyncio
    async def test_parse_multiple_authors(self):
        """Test parsing article with multiple authors."""
        xml_data = """<?xml version="1.0"?>
        <PubmedArticleSet>
            <PubmedArticle>
                <MedlineCitation>
                    <PMID>12345678</PMID>
                    <Article>
                        <ArticleTitle>Test</ArticleTitle>
                        <AuthorList>
                            <Author>
                                <LastName>Smith</LastName>
                                <ForeName>John</ForeName>
                            </Author>
                            <Author>
                                <LastName>Doe</LastName>
                                <ForeName>Jane</ForeName>
                            </Author>
                            <Author>
                                <LastName>Johnson</LastName>
                                <ForeName>Bob</ForeName>
                            </Author>
                        </AuthorList>
                        <Journal>
                            <Title>Test</Title>
                        </Journal>
                    </Article>
                </MedlineCitation>
            </PubmedArticle>
        </PubmedArticleSet>
        """
        
        client = EFetchClient()
        articles = client._parse_efetch_response(xml_data)
        
        assert len(articles[0].authors) == 3
        assert articles[0].authors[0].last_name == "Smith"
        assert articles[0].authors[1].last_name == "Doe"
        assert articles[0].authors[2].last_name == "Johnson"
    
    @pytest.mark.asyncio
    async def test_parse_mesh_terms(self):
        """Test parsing MeSH terms."""
        xml_data = """<?xml version="1.0"?>
        <PubmedArticleSet>
            <PubmedArticle>
                <MedlineCitation>
                    <PMID>12345678</PMID>
                    <Article>
                        <ArticleTitle>Test</ArticleTitle>
                        <Journal><Title>Test</Title></Journal>
                    </Article>
                    <MeshHeadingList>
                        <MeshHeading>
                            <DescriptorName MajorTopicYN="Y">Neoplasms</DescriptorName>
                            <QualifierName>therapy</QualifierName>
                        </MeshHeading>
                        <MeshHeading>
                            <DescriptorName MajorTopicYN="N">Humans</DescriptorName>
                        </MeshHeading>
                    </MeshHeadingList>
                </MedlineCitation>
            </PubmedArticle>
        </PubmedArticleSet>
        """
        
        client = EFetchClient()
        articles = client._parse_efetch_response(xml_data)
        
        assert len(articles[0].mesh_terms) == 2
        assert articles[0].mesh_terms[0].descriptor_name == "Neoplasms"
        assert articles[0].mesh_terms[0].qualifier_name == "therapy"
        assert articles[0].mesh_terms[0].major_topic is True
        assert articles[0].mesh_terms[1].descriptor_name == "Humans"
        assert articles[0].mesh_terms[1].major_topic is False
    
    @pytest.mark.asyncio
    async def test_fetch_with_rate_limiting(self):
        """Test that fetch uses rate limiter."""
        limiter = AsyncRateLimiter(rate=10.0)
        client = EFetchClient(rate_limiter=limiter)
        
        mock_response = """<?xml version="1.0"?>
        <PubmedArticleSet>
            <PubmedArticle>
                <MedlineCitation>
                    <PMID>12345678</PMID>
                    <Article>
                        <ArticleTitle>Test</ArticleTitle>
                        <Journal><Title>Test</Title></Journal>
                    </Article>
                </MedlineCitation>
            </PubmedArticle>
        </PubmedArticleSet>
        """
        
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response_obj = AsyncMock()
            mock_response_obj.status = 200
            mock_response_obj.text = AsyncMock(return_value=mock_response)
            mock_response_obj.raise_for_status = MagicMock()
            
            mock_context = AsyncMock()
            mock_context.__aenter__.return_value = mock_response_obj
            mock_context.__aexit__.return_value = None
            
            mock_session_instance = MagicMock()
            mock_session_instance.get.return_value = mock_context
            mock_session_instance.__aenter__.return_value = mock_session_instance
            mock_session_instance.__aexit__.return_value = None
            
            mock_session.return_value = mock_session_instance
            
            await client.fetch(["12345678"])
            
            stats = limiter.get_stats()
            assert stats.total_requests == 1
