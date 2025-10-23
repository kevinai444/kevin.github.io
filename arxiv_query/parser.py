import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List, Optional, Tuple

from arxiv_query.models import LiteratureRecord, ArxivMetrics


class ArxivXMLParser:
    """Parser for arXiv API XML responses."""
    
    ATOM_NS = "{http://www.w3.org/2005/Atom}"
    ARXIV_NS = "{http://arxiv.org/schemas/atom}"
    OPENSEARCH_NS = "{http://a9.com/-/spec/opensearch/1.1/}"
    
    @classmethod
    def parse_response(cls, xml_content: str) -> Tuple[List[LiteratureRecord], ArxivMetrics]:
        """Parse arXiv API XML response into records and metrics.
        
        Args:
            xml_content: Raw XML response from arXiv API
            
        Returns:
            Tuple of (list of LiteratureRecord, ArxivMetrics)
        """
        try:
            root = ET.fromstring(xml_content)
        except ET.ParseError as e:
            metrics = ArxivMetrics()
            metrics.add_error(f"XML parse error: {str(e)}")
            return [], metrics
        
        metrics = cls._parse_metadata(root)
        records = cls._parse_entries(root, metrics)
        
        return records, metrics
    
    @classmethod
    def _parse_metadata(cls, root: ET.Element) -> ArxivMetrics:
        """Parse OpenSearch metadata from feed."""
        metrics = ArxivMetrics()
        
        total_results_elem = root.find(f"{cls.OPENSEARCH_NS}totalResults")
        if total_results_elem is not None and total_results_elem.text:
            metrics.total_results = int(total_results_elem.text)
        
        start_index_elem = root.find(f"{cls.OPENSEARCH_NS}startIndex")
        if start_index_elem is not None and start_index_elem.text:
            metrics.start_index = int(start_index_elem.text)
        
        items_per_page_elem = root.find(f"{cls.OPENSEARCH_NS}itemsPerPage")
        if items_per_page_elem is not None and items_per_page_elem.text:
            metrics.results_returned = int(items_per_page_elem.text)
        
        return metrics
    
    @classmethod
    def _parse_entries(cls, root: ET.Element, metrics: ArxivMetrics) -> List[LiteratureRecord]:
        """Parse entry elements into LiteratureRecord objects."""
        records = []
        
        for entry in root.findall(f"{cls.ATOM_NS}entry"):
            try:
                record = cls._parse_entry(entry)
                records.append(record)
            except Exception as e:
                metrics.add_error(f"Error parsing entry: {str(e)}")
        
        return records
    
    @classmethod
    def _parse_entry(cls, entry: ET.Element) -> LiteratureRecord:
        """Parse a single entry element into a LiteratureRecord."""
        id_elem = entry.find(f"{cls.ATOM_NS}id")
        arxiv_id = cls._extract_arxiv_id(id_elem.text if id_elem is not None else "")
        
        title_elem = entry.find(f"{cls.ATOM_NS}title")
        title = cls._clean_text(title_elem.text if title_elem is not None else "")
        
        summary_elem = entry.find(f"{cls.ATOM_NS}summary")
        abstract = cls._clean_text(summary_elem.text if summary_elem is not None else "")
        
        authors = cls._parse_authors(entry)
        
        published_elem = entry.find(f"{cls.ATOM_NS}published")
        published = cls._parse_datetime(published_elem.text if published_elem is not None else "")
        
        updated_elem = entry.find(f"{cls.ATOM_NS}updated")
        updated = cls._parse_datetime(updated_elem.text if updated_elem is not None else "")
        
        categories = cls._parse_categories(entry)
        
        pdf_url = cls._parse_pdf_url(entry)
        
        primary_category_elem = entry.find(f"{cls.ARXIV_NS}primary_category")
        primary_category = None
        if primary_category_elem is not None:
            primary_category = primary_category_elem.get("term")
        
        doi_elem = entry.find(f"{cls.ARXIV_NS}doi")
        doi = doi_elem.text if doi_elem is not None and doi_elem.text else None
        
        journal_ref_elem = entry.find(f"{cls.ARXIV_NS}journal_ref")
        journal_ref = journal_ref_elem.text if journal_ref_elem is not None and journal_ref_elem.text else None
        
        comment_elem = entry.find(f"{cls.ARXIV_NS}comment")
        comment = comment_elem.text if comment_elem is not None and comment_elem.text else None
        
        return LiteratureRecord(
            id=arxiv_id,
            title=title,
            abstract=abstract,
            authors=authors,
            categories=categories,
            published=published,
            updated=updated,
            pdf_url=pdf_url,
            doi=doi,
            journal_ref=journal_ref,
            comment=comment,
            primary_category=primary_category,
        )
    
    @staticmethod
    def _extract_arxiv_id(id_url: str) -> str:
        """Extract arXiv ID from full URL."""
        if "/" in id_url:
            return id_url.split("/")[-1]
        return id_url
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """Clean and normalize text content."""
        return " ".join(text.split())
    
    @classmethod
    def _parse_authors(cls, entry: ET.Element) -> List[str]:
        """Parse author elements."""
        authors = []
        for author_elem in entry.findall(f"{cls.ATOM_NS}author"):
            name_elem = author_elem.find(f"{cls.ATOM_NS}name")
            if name_elem is not None and name_elem.text:
                authors.append(name_elem.text.strip())
        return authors
    
    @classmethod
    def _parse_categories(cls, entry: ET.Element) -> List[str]:
        """Parse category elements."""
        categories = []
        for category_elem in entry.findall(f"{cls.ATOM_NS}category"):
            term = category_elem.get("term")
            if term:
                categories.append(term)
        return categories
    
    @classmethod
    def _parse_pdf_url(cls, entry: ET.Element) -> Optional[str]:
        """Parse PDF URL from link elements."""
        for link_elem in entry.findall(f"{cls.ATOM_NS}link"):
            if link_elem.get("type") == "application/pdf":
                return link_elem.get("href")
        return None
    
    @staticmethod
    def _parse_datetime(date_str: str) -> datetime:
        """Parse ISO 8601 datetime string."""
        if not date_str:
            return datetime.now()
        
        try:
            if "T" in date_str:
                if date_str.endswith("Z"):
                    date_str = date_str[:-1] + "+00:00"
                return datetime.fromisoformat(date_str.replace("+00:00", ""))
            else:
                return datetime.fromisoformat(date_str)
        except (ValueError, AttributeError):
            return datetime.now()
