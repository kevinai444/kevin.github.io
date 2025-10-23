import asyncio
import logging
from typing import Optional, Dict, Any
from lxml import etree
import aiohttp
from src.models.pubmed_models import ESearchResult, QueryBuilder
from src.services.pubmed.rate_limiter import AsyncRateLimiter

logger = logging.getLogger(__name__)


class ESearchClient:
    """
    PubMed ESearch client for PMID retrieval with rate limiting.
    
    Supports query building with boolean operators and field selection.
    """
    
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    
    def __init__(
        self,
        rate_limiter: Optional[AsyncRateLimiter] = None,
        api_key: Optional[str] = None,
        email: Optional[str] = None,
        max_retries: int = 3,
        timeout: int = 30
    ):
        """
        Initialize the ESearch client.
        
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
    
    def create_query_builder(self) -> QueryBuilder:
        """Create a new query builder instance."""
        return QueryBuilder()
    
    async def search(
        self,
        query: str,
        retmax: int = 20,
        retstart: int = 0,
        sort: Optional[str] = None,
        use_history: bool = False,
        **kwargs
    ) -> ESearchResult:
        """
        Search PubMed for articles matching the query.
        
        Args:
            query: Search query (use QueryBuilder for complex queries)
            retmax: Maximum number of PMIDs to return (default: 20)
            retstart: Starting index for pagination (default: 0)
            sort: Sort order (e.g., 'relevance', 'pub_date')
            use_history: Whether to use NCBI history server
            **kwargs: Additional parameters for esearch
            
        Returns:
            ESearchResult with PMIDs and metadata
            
        Raises:
            aiohttp.ClientError: For HTTP errors
            ValueError: For XML parsing errors
        """
        params = {
            "db": "pubmed",
            "term": query,
            "retmax": retmax,
            "retstart": retstart,
            "retmode": "xml",
        }
        
        if self.api_key:
            params["api_key"] = self.api_key
        
        if self.email:
            params["email"] = self.email
        
        if sort:
            params["sort"] = sort
        
        if use_history:
            params["usehistory"] = "y"
        
        params.update(kwargs)
        
        for attempt in range(self.max_retries):
            try:
                await self.rate_limiter.acquire()
                
                async with aiohttp.ClientSession(timeout=self.timeout) as session:
                    logger.info(f"ESearch request: query='{query}' retmax={retmax} retstart={retstart}")
                    
                    async with session.get(self.BASE_URL, params=params) as response:
                        if response.status == 429:
                            wait_time = self._get_retry_after(response) or (2 ** attempt)
                            logger.warning(f"Rate limited (429), waiting {wait_time}s before retry")
                            await asyncio.sleep(wait_time)
                            continue
                        
                        response.raise_for_status()
                        xml_data = await response.text()
                        
                        return self._parse_esearch_response(xml_data)
            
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
    
    def _parse_esearch_response(self, xml_data: str) -> ESearchResult:
        """Parse XML response from ESearch."""
        try:
            root = etree.fromstring(xml_data.encode('utf-8'))
            
            count = int(root.findtext(".//Count", "0"))
            ret_max = int(root.findtext(".//RetMax", "0"))
            ret_start = int(root.findtext(".//RetStart", "0"))
            
            pmids = [id_elem.text for id_elem in root.findall(".//Id") if id_elem.text]
            
            query_translation = root.findtext(".//QueryTranslation")
            web_env = root.findtext(".//WebEnv")
            query_key = root.findtext(".//QueryKey")
            
            error_list = root.find(".//ErrorList")
            if error_list is not None:
                errors = [err.text for err in error_list.findall(".//PhraseNotFound")]
                if errors:
                    logger.warning(f"Query phrases not found: {errors}")
            
            logger.info(f"ESearch result: count={count}, ret_max={ret_max}, pmids={len(pmids)}")
            
            return ESearchResult(
                count=count,
                ret_max=ret_max,
                ret_start=ret_start,
                query_translation=query_translation,
                pmids=pmids,
                web_env=web_env,
                query_key=query_key
            )
        
        except etree.XMLSyntaxError as e:
            logger.error(f"XML parsing error: {e}")
            raise ValueError(f"Invalid XML response: {e}")
        
        except Exception as e:
            logger.error(f"Error parsing ESearch response: {e}")
            raise
    
    def _get_retry_after(self, response: aiohttp.ClientResponse) -> Optional[int]:
        """Get Retry-After header value if present."""
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                return int(retry_after)
            except ValueError:
                return None
        return None
