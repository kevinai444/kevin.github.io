import pytest
from arxiv_query.query_builder import QueryBuilder


class TestQueryBuilder:
    """Tests for QueryBuilder functionality."""
    
    def test_empty_query_builder(self):
        """Test building query with no fields returns all:*"""
        builder = QueryBuilder()
        query = builder.build_search_query()
        assert query == "all:*"
    
    def test_title_search(self):
        """Test building query with title field."""
        builder = QueryBuilder()
        builder.with_title("quantum computing")
        query = builder.build_search_query()
        assert query == 'ti:"quantum computing"'
    
    def test_abstract_search(self):
        """Test building query with abstract field."""
        builder = QueryBuilder()
        builder.with_abstract("machine learning")
        query = builder.build_search_query()
        assert query == 'abs:"machine learning"'
    
    def test_author_search(self):
        """Test building query with author field."""
        builder = QueryBuilder()
        builder.with_author("John Doe")
        query = builder.build_search_query()
        assert query == 'au:"John Doe"'
    
    def test_category_search(self):
        """Test building query with category field."""
        builder = QueryBuilder()
        builder.with_category("cs.AI")
        query = builder.build_search_query()
        assert query == "cat:cs.AI"
    
    def test_single_word_no_quotes(self):
        """Test single word searches don't get quoted."""
        builder = QueryBuilder()
        builder.with_title("quantum")
        query = builder.build_search_query()
        assert query == "ti:quantum"
    
    def test_combined_fields(self):
        """Test combining multiple search fields with AND."""
        builder = QueryBuilder()
        builder.with_title("quantum").with_author("Einstein")
        query = builder.build_search_query()
        assert query == "ti:quantum+AND+au:Einstein"
    
    def test_all_fields_combined(self):
        """Test combining all search fields."""
        builder = QueryBuilder()
        builder.with_title("quantum").with_abstract("physics").with_author("Feynman").with_category("quant-ph")
        query = builder.build_search_query()
        assert query == "ti:quantum+AND+abs:physics+AND+au:Feynman+AND+cat:quant-ph"
    
    def test_pagination_defaults(self):
        """Test default pagination parameters."""
        builder = QueryBuilder()
        url = builder.build_url()
        assert "start=0" in url
        assert "max_results=10" in url
    
    def test_pagination_custom_values(self):
        """Test custom pagination parameters."""
        builder = QueryBuilder()
        builder.with_pagination(start=50, max_results=100)
        url = builder.build_url()
        assert "start=50" in url
        assert "max_results=100" in url
    
    def test_pagination_max_cap(self):
        """Test that max_results is capped at 100."""
        builder = QueryBuilder()
        builder.with_pagination(start=0, max_results=200)
        url = builder.build_url()
        assert "max_results=100" in url
    
    def test_full_url_construction(self):
        """Test complete URL construction."""
        builder = QueryBuilder()
        builder.with_title("quantum").with_pagination(start=10, max_results=20)
        url = builder.build_url()
        
        assert url.startswith("http://export.arxiv.org/api/query?")
        assert "search_query=ti%3Aquantum" in url
        assert "start=10" in url
        assert "max_results=20" in url
    
    def test_fluent_interface(self):
        """Test that builder methods return self for chaining."""
        builder = QueryBuilder()
        result = builder.with_title("test").with_author("author").with_pagination(0, 10)
        assert result is builder
    
    def test_reset(self):
        """Test reset clears all parameters."""
        builder = QueryBuilder()
        builder.with_title("test").with_author("author").with_pagination(50, 100)
        builder.reset()
        
        query = builder.build_search_query()
        assert query == "all:*"
        
        url = builder.build_url()
        assert "start=0" in url
        assert "max_results=10" in url
    
    def test_query_escaping(self):
        """Test that multi-word queries are properly escaped."""
        builder = QueryBuilder()
        builder.with_title("deep neural networks")
        query = builder.build_search_query()
        assert 'ti:"deep neural networks"' in query
