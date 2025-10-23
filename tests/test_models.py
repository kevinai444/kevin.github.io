import pytest
from datetime import datetime
from arxiv_query.models import LiteratureRecord, ArxivMetrics


class TestLiteratureRecord:
    """Tests for LiteratureRecord model."""
    
    def test_create_basic_record(self):
        """Test creating a basic literature record."""
        record = LiteratureRecord(
            id="2301.00001",
            title="Test Paper",
            abstract="Test abstract",
            authors=["Author 1", "Author 2"],
            categories=["cs.AI"],
            published=datetime(2023, 1, 1),
            updated=datetime(2023, 1, 15),
        )
        
        assert record.id == "2301.00001"
        assert record.title == "Test Paper"
        assert len(record.authors) == 2
        assert len(record.categories) == 1
    
    def test_create_full_record(self):
        """Test creating a record with all optional fields."""
        record = LiteratureRecord(
            id="2301.00001",
            title="Test Paper",
            abstract="Test abstract",
            authors=["Author 1"],
            categories=["cs.AI"],
            published=datetime(2023, 1, 1),
            updated=datetime(2023, 1, 15),
            pdf_url="http://arxiv.org/pdf/2301.00001.pdf",
            doi="10.1234/test",
            journal_ref="Nature 2023",
            comment="10 pages",
            primary_category="cs.AI",
        )
        
        assert record.pdf_url == "http://arxiv.org/pdf/2301.00001.pdf"
        assert record.doi == "10.1234/test"
        assert record.journal_ref == "Nature 2023"
        assert record.comment == "10 pages"
        assert record.primary_category == "cs.AI"
    
    def test_empty_lists_initialized(self):
        """Test that empty lists are initialized for authors and categories."""
        record = LiteratureRecord(
            id="test",
            title="Test",
            abstract="Test",
            authors=[],
            categories=[],
            published=datetime.now(),
            updated=datetime.now(),
        )
        
        assert record.authors == []
        assert record.categories == []


class TestArxivMetrics:
    """Tests for ArxivMetrics model."""
    
    def test_create_default_metrics(self):
        """Test creating metrics with default values."""
        metrics = ArxivMetrics()
        
        assert metrics.total_results == 0
        assert metrics.results_returned == 0
        assert metrics.start_index == 0
        assert metrics.request_duration_ms == 0.0
        assert metrics.retry_count == 0
        assert metrics.errors == []
        assert not metrics.has_errors()
    
    def test_create_metrics_with_values(self):
        """Test creating metrics with custom values."""
        metrics = ArxivMetrics(
            total_results=100,
            results_returned=10,
            start_index=0,
            request_duration_ms=250.5,
            retry_count=2,
        )
        
        assert metrics.total_results == 100
        assert metrics.results_returned == 10
        assert metrics.request_duration_ms == 250.5
        assert metrics.retry_count == 2
    
    def test_add_error(self):
        """Test adding errors to metrics."""
        metrics = ArxivMetrics()
        
        metrics.add_error("Error 1")
        assert len(metrics.errors) == 1
        assert metrics.has_errors()
        
        metrics.add_error("Error 2")
        assert len(metrics.errors) == 2
        assert "Error 1" in metrics.errors
        assert "Error 2" in metrics.errors
    
    def test_has_errors(self):
        """Test has_errors method."""
        metrics = ArxivMetrics()
        assert not metrics.has_errors()
        
        metrics.add_error("Test error")
        assert metrics.has_errors()
