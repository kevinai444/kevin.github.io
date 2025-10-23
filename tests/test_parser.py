import pytest
from datetime import datetime
from arxiv_query.parser import ArxivXMLParser
from tests.fixtures import (
    SAMPLE_ARXIV_RESPONSE,
    EMPTY_ARXIV_RESPONSE,
    PAGINATED_ARXIV_RESPONSE,
    INVALID_XML,
)


class TestArxivXMLParser:
    """Tests for ArxivXMLParser functionality."""
    
    def test_parse_sample_response(self):
        """Test parsing a valid arXiv response with multiple entries."""
        records, metrics = ArxivXMLParser.parse_response(SAMPLE_ARXIV_RESPONSE)
        
        assert len(records) == 2
        assert metrics.total_results == 2000
        assert metrics.start_index == 0
        assert metrics.results_returned == 2
        assert not metrics.has_errors()
    
    def test_parse_first_entry_details(self):
        """Test detailed parsing of first entry."""
        records, _ = ArxivXMLParser.parse_response(SAMPLE_ARXIV_RESPONSE)
        
        record = records[0]
        assert record.id == "2301.00001v1"
        assert record.title == "Sample Paper on Quantum Computing"
        assert "quantum computing" in record.abstract
        assert len(record.authors) == 2
        assert "John Doe" in record.authors
        assert "Jane Smith" in record.authors
        assert record.doi == "10.1234/sample.doi"
        assert record.pdf_url == "http://arxiv.org/pdf/2301.00001v1"
        assert record.primary_category == "quant-ph"
        assert "quant-ph" in record.categories
        assert "cs.IT" in record.categories
        assert record.comment == "12 pages, 3 figures"
        assert record.journal_ref == "Nature 2023"
    
    def test_parse_second_entry_details(self):
        """Test detailed parsing of second entry."""
        records, _ = ArxivXMLParser.parse_response(SAMPLE_ARXIV_RESPONSE)
        
        record = records[1]
        assert record.id == "2301.00002v2"
        assert record.title == "Machine Learning Applications in Physics"
        assert "machine learning" in record.abstract
        assert len(record.authors) == 1
        assert "Alice Johnson" in record.authors
        assert record.doi is None
        assert record.pdf_url == "http://arxiv.org/pdf/2301.00002v2"
        assert record.primary_category == "physics.data-an"
        assert "physics.data-an" in record.categories
        assert "cs.LG" in record.categories
    
    def test_parse_dates(self):
        """Test parsing of published and updated dates."""
        records, _ = ArxivXMLParser.parse_response(SAMPLE_ARXIV_RESPONSE)
        
        record = records[0]
        assert isinstance(record.published, datetime)
        assert isinstance(record.updated, datetime)
        assert record.published.year == 2023
        assert record.published.month == 1
        assert record.published.day == 1
    
    def test_parse_empty_response(self):
        """Test parsing response with no entries."""
        records, metrics = ArxivXMLParser.parse_response(EMPTY_ARXIV_RESPONSE)
        
        assert len(records) == 0
        assert metrics.total_results == 0
        assert metrics.start_index == 0
        assert metrics.results_returned == 0
        assert not metrics.has_errors()
    
    def test_parse_paginated_response(self):
        """Test parsing paginated response with correct metadata."""
        records, metrics = ArxivXMLParser.parse_response(PAGINATED_ARXIV_RESPONSE)
        
        assert len(records) == 1
        assert metrics.total_results == 500
        assert metrics.start_index == 50
        assert metrics.results_returned == 100
    
    def test_parse_invalid_xml(self):
        """Test parsing invalid XML returns error in metrics."""
        records, metrics = ArxivXMLParser.parse_response(INVALID_XML)
        
        assert len(records) == 0
        assert metrics.has_errors()
        assert len(metrics.errors) > 0
        assert "XML parse error" in metrics.errors[0]
    
    def test_extract_arxiv_id(self):
        """Test extraction of arXiv ID from URL."""
        id_url = "http://arxiv.org/abs/2301.00001v1"
        arxiv_id = ArxivXMLParser._extract_arxiv_id(id_url)
        assert arxiv_id == "2301.00001v1"
    
    def test_extract_arxiv_id_no_url(self):
        """Test extraction when ID is not a URL."""
        arxiv_id = ArxivXMLParser._extract_arxiv_id("2301.00001v1")
        assert arxiv_id == "2301.00001v1"
    
    def test_clean_text(self):
        """Test text cleaning removes extra whitespace."""
        text = "  This is   a test\n  with   extra  spaces  "
        cleaned = ArxivXMLParser._clean_text(text)
        assert cleaned == "This is a test with extra spaces"
    
    def test_empty_entry_parses_with_defaults(self):
        """Test that empty entries parse with default values."""
        empty_entry_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <feed xmlns="http://www.w3.org/2005/Atom" xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/">
          <opensearch:totalResults>1</opensearch:totalResults>
          <opensearch:startIndex>0</opensearch:startIndex>
          <opensearch:itemsPerPage>1</opensearch:itemsPerPage>
          <entry xmlns="http://www.w3.org/2005/Atom">
          </entry>
        </feed>
        """
        records, metrics = ArxivXMLParser.parse_response(empty_entry_xml)
        
        assert len(records) == 1
        assert records[0].id == ""
        assert records[0].title == ""
        assert records[0].abstract == ""
