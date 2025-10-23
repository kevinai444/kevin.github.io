import asyncio
import logging
from typing import Optional, List, Dict, Any
from lxml import etree
import aiohttp
from src.models.pubmed_models import ArticleMetadata, Author, MeshTerm
from src.services.pubmed.rate_limiter import AsyncRateLimiter

logger = logging.getLogger(__name__)


class EFetchClient:
    """
    PubMed EFetch client for fetching article metadata with rate limiting.
    
    Supports batch fetching (up to 200 PMIDs) and parses XML for detailed metadata.
    """
    
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    MAX_BATCH_SIZE = 200
    
    def __init__(
        self,
        rate_limiter: Optional[AsyncRateLimiter] = None,
        api_key: Optional[str] = None,
        email: Optional[str] = None,
        max_retries: int = 3,
        timeout: int = 60
    ):
        """
        Initialize the EFetch client.
        
        Args:
            rate_limiter: Rate limiter instance (default: 3 req/sec)
            api_key: NCBI API key for higher rate limits
            email: Contact email (required by NCBI guidelines)
            max_retries: Maximum number of retries for failed requests
            timeout: Request timeout in seconds
        """
        if api_key:
            self.rate_limiter = rate_limiter or AsyncRateLimiter(rate=10.0)
        else:
            self.rate_limiter = rate_limiter or AsyncRateLimiter(rate=3.0)
        
        self.api_key = api_key
        self.email = email
        self.max_retries = max_retries
        self.timeout = aiohttp.ClientTimeout(total=timeout)
    
    async def fetch(
        self,
        pmids: List[str],
        batch_size: Optional[int] = None
    ) -> List[ArticleMetadata]:
        """
        Fetch article metadata for a list of PMIDs.
        
        Args:
            pmids: List of PubMed IDs
            batch_size: Batch size for fetching (default: 200, max: 200)
            
        Returns:
            List of ArticleMetadata objects
            
        Raises:
            aiohttp.ClientError: For HTTP errors
            ValueError: For XML parsing errors or invalid batch size
        """
        if not pmids:
            return []
        
        batch_size = batch_size or self.MAX_BATCH_SIZE
        if batch_size > self.MAX_BATCH_SIZE:
            raise ValueError(f"Batch size cannot exceed {self.MAX_BATCH_SIZE}")
        
        all_articles = []
        
        for i in range(0, len(pmids), batch_size):
            batch = pmids[i:i + batch_size]
            logger.info(f"Fetching batch {i // batch_size + 1}: {len(batch)} PMIDs")
            
            articles = await self._fetch_batch(batch)
            all_articles.extend(articles)
        
        return all_articles
    
    async def _fetch_batch(self, pmids: List[str]) -> List[ArticleMetadata]:
        """Fetch a single batch of articles."""
        pmid_str = ",".join(pmids)
        
        params = {
            "db": "pubmed",
            "id": pmid_str,
            "retmode": "xml",
        }
        
        if self.api_key:
            params["api_key"] = self.api_key
        
        if self.email:
            params["email"] = self.email
        
        for attempt in range(self.max_retries):
            try:
                await self.rate_limiter.acquire()
                
                async with aiohttp.ClientSession(timeout=self.timeout) as session:
                    logger.debug(f"EFetch request: {len(pmids)} PMIDs")
                    
                    async with session.get(self.BASE_URL, params=params) as response:
                        if response.status == 429:
                            wait_time = self._get_retry_after(response) or (2 ** attempt)
                            logger.warning(f"Rate limited (429), waiting {wait_time}s before retry")
                            await asyncio.sleep(wait_time)
                            continue
                        
                        response.raise_for_status()
                        xml_data = await response.text()
                        
                        return self._parse_efetch_response(xml_data)
            
            except aiohttp.ClientError as e:
                logger.error(f"HTTP error on attempt {attempt + 1}/{self.max_retries}: {e}")
                if attempt == self.max_retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt)
            
            except Exception as e:
                logger.error(f"Unexpected error on attempt {attempt + 1}/{self.max_retries}: {e}")
                if attempt == self.max_retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt)
        
        raise RuntimeError(f"Failed after {self.max_retries} attempts")
    
    def _parse_efetch_response(self, xml_data: str) -> List[ArticleMetadata]:
        """Parse XML response from EFetch."""
        articles = []
        
        try:
            root = etree.fromstring(xml_data.encode('utf-8'))
            
            for article_elem in root.findall(".//PubmedArticle"):
                try:
                    article = self._parse_article(article_elem)
                    articles.append(article)
                except Exception as e:
                    pmid = article_elem.findtext(".//PMID", "unknown")
                    logger.error(f"Error parsing article {pmid}: {e}")
            
            logger.info(f"Parsed {len(articles)} articles successfully")
            return articles
        
        except etree.XMLSyntaxError as e:
            logger.error(f"XML parsing error: {e}")
            raise ValueError(f"Invalid XML response: {e}")
        
        except Exception as e:
            logger.error(f"Error parsing EFetch response: {e}")
            raise
    
    def _parse_article(self, article_elem) -> ArticleMetadata:
        """Parse a single PubmedArticle element."""
        medline_citation = article_elem.find(".//MedlineCitation")
        article_node = medline_citation.find(".//Article")
        
        pmid = medline_citation.findtext(".//PMID", "")
        
        title_elem = article_node.find(".//ArticleTitle")
        title = "".join(title_elem.itertext()) if title_elem is not None else ""
        
        abstract_texts = article_node.findall(".//AbstractText")
        if abstract_texts:
            abstract = " ".join("".join(elem.itertext()) for elem in abstract_texts)
        else:
            abstract = None
        
        authors = self._parse_authors(article_node)
        
        journal = article_node.findtext(".//Journal/Title")
        journal_iso = article_node.findtext(".//Journal/ISOAbbreviation")
        
        pub_date_node = article_node.find(".//Journal/JournalIssue/PubDate")
        pub_date = self._parse_pub_date(pub_date_node)
        
        doi = None
        pmc_id = None
        for id_elem in article_elem.findall(".//ArticleId"):
            id_type = id_elem.get("IdType")
            if id_type == "doi":
                doi = id_elem.text
            elif id_type == "pmc":
                pmc_id = id_elem.text
        
        mesh_terms = self._parse_mesh_terms(medline_citation)
        
        article_type = [pt.text for pt in article_node.findall(".//PublicationType") if pt.text]
        
        language_elem = article_node.find(".//Language")
        language = language_elem.text if language_elem is not None else None
        
        country = medline_citation.findtext(".//MedlineJournalInfo/Country")
        
        issn = article_node.findtext(".//Journal/ISSN")
        volume = article_node.findtext(".//Journal/JournalIssue/Volume")
        issue = article_node.findtext(".//Journal/JournalIssue/Issue")
        
        pagination = article_node.find(".//Pagination")
        pages = pagination.findtext(".//MedlinePgn") if pagination is not None else None
        
        return ArticleMetadata(
            pmid=pmid,
            title=title,
            abstract=abstract,
            authors=authors,
            journal=journal,
            journal_iso=journal_iso,
            pub_date=pub_date,
            doi=doi,
            pmc_id=pmc_id,
            mesh_terms=mesh_terms,
            article_type=article_type,
            language=language,
            country=country,
            issn=issn,
            volume=volume,
            issue=issue,
            pages=pages
        )
    
    def _parse_authors(self, article_node) -> List[Author]:
        """Parse author list from article node."""
        authors = []
        
        author_list = article_node.find(".//AuthorList")
        if author_list is None:
            return authors
        
        for author_elem in author_list.findall(".//Author"):
            last_name = author_elem.findtext(".//LastName")
            if not last_name:
                continue
            
            fore_name = author_elem.findtext(".//ForeName")
            initials = author_elem.findtext(".//Initials")
            
            affiliation_elem = author_elem.find(".//AffiliationInfo/Affiliation")
            affiliation = affiliation_elem.text if affiliation_elem is not None else None
            
            authors.append(Author(
                last_name=last_name,
                fore_name=fore_name,
                initials=initials,
                affiliation=affiliation
            ))
        
        return authors
    
    def _parse_mesh_terms(self, medline_citation) -> List[MeshTerm]:
        """Parse MeSH terms from medline citation."""
        mesh_terms = []
        
        mesh_heading_list = medline_citation.find(".//MeshHeadingList")
        if mesh_heading_list is None:
            return mesh_terms
        
        for mesh_heading in mesh_heading_list.findall(".//MeshHeading"):
            descriptor = mesh_heading.find(".//DescriptorName")
            if descriptor is None:
                continue
            
            descriptor_name = descriptor.text
            major_topic = descriptor.get("MajorTopicYN", "N") == "Y"
            
            qualifier_elem = mesh_heading.find(".//QualifierName")
            qualifier_name = qualifier_elem.text if qualifier_elem is not None else None
            
            mesh_terms.append(MeshTerm(
                descriptor_name=descriptor_name,
                qualifier_name=qualifier_name,
                major_topic=major_topic
            ))
        
        return mesh_terms
    
    def _parse_pub_date(self, pub_date_node) -> Optional[str]:
        """Parse publication date from PubDate node."""
        if pub_date_node is None:
            return None
        
        year = pub_date_node.findtext(".//Year")
        month = pub_date_node.findtext(".//Month")
        day = pub_date_node.findtext(".//Day")
        
        if year:
            parts = [year]
            if month:
                parts.append(month)
                if day:
                    parts.append(day)
            return " ".join(parts)
        
        medline_date = pub_date_node.findtext(".//MedlineDate")
        return medline_date
    
    def _get_retry_after(self, response: aiohttp.ClientResponse) -> Optional[int]:
        """Get Retry-After header value if present."""
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                return int(retry_after)
            except ValueError:
                return None
        return None
