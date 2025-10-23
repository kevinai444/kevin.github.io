# PubMed E-utilities Client Documentation

## Overview

A fully-featured async PubMed E-utilities client with strict rate limiting, designed to query and fetch article metadata from the PubMed database while respecting NCBI's API guidelines.

## Key Features

### 1. Strict Rate Limiting
- **Token Bucket Algorithm**: Ensures smooth rate limiting with burst capability
- **Default**: 3 requests/second (NCBI E-utilities without API key)
- **With API Key**: 10 requests/second
- **Queueing**: Automatic request queuing when rate limit is reached
- **Statistics**: Built-in metrics tracking (total, allowed, throttled requests)

### 2. Query Builder
- **Boolean Operators**: Support for AND, OR, NOT
- **Field Selection**: Search specific fields (Title, Abstract, MeSH Terms, etc.)
- **Fluent Interface**: Chainable methods for easy query construction
- **Complex Queries**: Build sophisticated multi-field queries

### 3. ESearch Client
- **PMID Retrieval**: Search PubMed and retrieve article IDs
- **Pagination**: Support for large result sets with retstart/retmax
- **History Server**: Optional NCBI history server support
- **Query Translation**: Returns how NCBI interpreted your query

### 4. EFetch Client
- **Batch Fetching**: Retrieve up to 200 PMIDs per request
- **Comprehensive Metadata**: Extracts 15+ fields per article
- **XML Parsing**: Robust XML parsing with error handling
- **Structured Data**: Returns Pydantic models for type safety

### 5. Error Handling
- **Retry Logic**: Automatic retry with exponential backoff
- **429 Handling**: Respects Retry-After headers
- **Timeout Management**: Configurable timeouts per request
- **XML Validation**: Graceful handling of malformed XML
- **Logging**: Comprehensive logging for debugging

## Installation

```bash
pip install aiohttp lxml pydantic
```

Required dependencies are in `requirements.txt`.

## Quick Start

### Basic Search and Fetch

```python
import asyncio
from src.services.pubmed import AsyncRateLimiter, ESearchClient, EFetchClient

async def main():
    # Create shared rate limiter
    limiter = AsyncRateLimiter(rate=3.0)
    
    # Initialize clients
    esearch = ESearchClient(
        rate_limiter=limiter,
        email="your@email.com"
    )
    efetch = EFetchClient(
        rate_limiter=limiter,
        email="your@email.com"
    )
    
    # Search for articles
    result = await esearch.search("cancer therapy", retmax=10)
    print(f"Found {result.count} articles")
    
    # Fetch article metadata
    articles = await efetch.fetch(result.pmids)
    
    for article in articles:
        print(f"{article.title}")
        print(f"  Journal: {article.journal}")
        print(f"  DOI: {article.doi}")

asyncio.run(main())
```

### Using Query Builder

```python
from src.services.pubmed import ESearchClient

async def search_with_builder():
    client = ESearchClient(email="your@email.com")
    
    # Build complex query
    builder = client.create_query_builder()
    query = (builder
        .add_term("deep learning", field="Title")
        .add_and("medical imaging", field="Abstract")
        .add_or("radiology", field="MeSH Terms")
        .add_not("review", field="Publication Type")
        .build())
    
    result = await client.search(query, retmax=50)
    return result
```

## Rate Limiting

### Configuration

```python
from src.services.pubmed import AsyncRateLimiter

# Default: 3 requests/second
limiter = AsyncRateLimiter(rate=3.0)

# With API key: 10 requests/second
limiter = AsyncRateLimiter(rate=10.0)

# Custom burst size
limiter = AsyncRateLimiter(rate=3.0, burst=5)
```

### Direct Usage

```python
async def rate_limited_operation():
    limiter = AsyncRateLimiter(rate=3.0)
    
    # Block until token is available
    await limiter.acquire()
    
    # Try without blocking
    if await limiter.try_acquire():
        print("Token acquired!")
    else:
        print("No tokens available")
    
    # Get statistics
    stats = limiter.get_stats()
    print(f"Total requests: {stats.total_requests}")
    print(f"Throttled: {stats.throttled_requests}")
```

### Context Manager

```python
async def with_context_manager():
    limiter = AsyncRateLimiter(rate=3.0)
    
    async with limiter:
        # Make API call
        pass
```

## Article Metadata

### Available Fields

The `ArticleMetadata` model includes:

- **Basic Info**: `pmid`, `title`, `abstract`
- **Authors**: List of `Author` objects (name, affiliation)
- **Journal**: `journal`, `journal_iso`, `issn`
- **Publication**: `pub_date`, `volume`, `issue`, `pages`
- **Identifiers**: `doi`, `pmc_id`
- **Classification**: `mesh_terms`, `article_type`
- **Other**: `language`, `country`

### Example Usage

```python
articles = await efetch.fetch(pmids)

for article in articles:
    # Authors
    for author in article.authors:
        print(f"{author.last_name}, {author.fore_name}")
        if author.affiliation:
            print(f"  {author.affiliation}")
    
    # MeSH terms
    for mesh in article.mesh_terms:
        print(f"- {mesh.descriptor_name}")
        if mesh.major_topic:
            print("  (Major topic)")
    
    # Article types
    print(f"Types: {', '.join(article.article_type)}")
```

## Advanced Usage

### Pagination

```python
async def paginate_results():
    client = ESearchClient(email="your@email.com")
    
    # First page
    result = await client.search("cancer", retmax=100, retstart=0)
    
    # Second page
    result = await client.search("cancer", retmax=100, retstart=100)
```

### Batch Processing

```python
async def process_large_dataset():
    esearch = ESearchClient(email="your@email.com")
    efetch = EFetchClient(email="your@email.com")
    
    # Get large PMID list
    result = await esearch.search("cancer", retmax=1000)
    
    # Fetch in batches of 200 (automatic)
    articles = await efetch.fetch(result.pmids, batch_size=200)
    
    return articles
```

### With NCBI API Key

```python
async def with_api_key():
    limiter = AsyncRateLimiter(rate=10.0)  # Higher rate limit
    
    client = ESearchClient(
        rate_limiter=limiter,
        api_key="your-ncbi-api-key",
        email="your@email.com"
    )
    
    result = await client.search("query", retmax=100)
```

### Error Handling

```python
import aiohttp

async def with_error_handling():
    try:
        client = ESearchClient(
            email="your@email.com",
            max_retries=5,
            timeout=60
        )
        
        result = await client.search("query")
    
    except aiohttp.ClientError as e:
        print(f"HTTP error: {e}")
    
    except ValueError as e:
        print(f"XML parsing error: {e}")
    
    except Exception as e:
        print(f"Unexpected error: {e}")
```

## Configuration

### Environment Variables

Add to `.env`:

```bash
# NCBI API key (optional, increases rate limit to 10 req/sec)
NCBI_API_KEY=your_api_key_here

# Contact email (required by NCBI guidelines)
NCBI_EMAIL=your@email.com

# Rate limit (requests per second)
PUBMED_RATE_LIMIT=3.0
```

### Using Config

```python
from src.config import config
from src.services.pubmed import AsyncRateLimiter, ESearchClient

limiter = AsyncRateLimiter(rate=config.PUBMED_RATE_LIMIT)
client = ESearchClient(
    rate_limiter=limiter,
    api_key=config.NCBI_API_KEY if config.NCBI_API_KEY else None,
    email=config.NCBI_EMAIL if config.NCBI_EMAIL else None
)
```

## Testing

### Run Tests

```bash
# All PubMed tests
pytest tests/test_rate_limiter.py tests/test_pubmed_clients.py tests/test_pubmed_integration.py -v

# Just rate limiter tests
pytest tests/test_rate_limiter.py -v

# Just client tests
pytest tests/test_pubmed_clients.py -v

# Integration tests
pytest tests/test_pubmed_integration.py -v
```

### Test Coverage

- **Rate Limiter**: 13 tests covering burst, throttling, concurrent requests
- **ESearch Client**: 4 tests for query building and searching
- **EFetch Client**: 6 tests for fetching and XML parsing
- **Integration**: 3 tests for complete workflows

## Best Practices

### 1. Share Rate Limiter

```python
# Good: Share limiter across clients
limiter = AsyncRateLimiter(rate=3.0)
esearch = ESearchClient(rate_limiter=limiter)
efetch = EFetchClient(rate_limiter=limiter)

# Bad: Separate limiters (may exceed rate)
esearch = ESearchClient()  # Creates own limiter
efetch = EFetchClient()    # Creates another limiter
```

### 2. Provide Email

```python
# Good: Always provide email (NCBI guideline)
client = ESearchClient(email="your@email.com")

# Acceptable but not ideal
client = ESearchClient()  # Works but NCBI prefers contact info
```

### 3. Handle Large Result Sets

```python
# Good: Use pagination for large datasets
async def get_all_results(query):
    client = ESearchClient(email="your@email.com")
    all_pmids = []
    
    batch_size = 100
    retstart = 0
    
    while True:
        result = await client.search(
            query, 
            retmax=batch_size,
            retstart=retstart
        )
        
        all_pmids.extend(result.pmids)
        
        if retstart + batch_size >= result.count:
            break
        
        retstart += batch_size
    
    return all_pmids
```

### 4. Monitor Rate Limiting

```python
async def monitor_usage():
    limiter = AsyncRateLimiter(rate=3.0)
    client = ESearchClient(rate_limiter=limiter)
    
    # Do work...
    await client.search("query1")
    await client.search("query2")
    
    # Check stats
    stats = limiter.get_stats()
    if stats.throttled_requests > stats.allowed_requests * 0.5:
        print("Warning: High throttle rate, consider slowing down")
```

## Performance Tips

1. **Batch Requests**: Use maximum batch size (200) for EFetch
2. **Reuse Clients**: Create clients once and reuse them
3. **Share Rate Limiter**: One limiter for all clients
4. **Use API Key**: Increases rate limit from 3 to 10 req/sec
5. **Async Concurrency**: Use `asyncio.gather()` for independent queries

## Troubleshooting

### Rate Limit Errors (429)

- **Symptom**: Getting 429 HTTP errors
- **Solution**: Client automatically retries with backoff
- **Check**: Verify you're sharing rate limiter across clients
- **Verify**: Check `limiter.get_stats()` to see actual request rate

### Timeout Errors

- **Symptom**: Requests timing out
- **Solution**: Increase timeout: `ESearchClient(timeout=60)`
- **Check**: Network connection and NCBI service status

### XML Parsing Errors

- **Symptom**: ValueError on parsing
- **Solution**: Client logs error and continues with other articles
- **Debug**: Enable debug logging to see raw XML

### Missing Metadata

- **Symptom**: Some fields are None
- **Solution**: Not all articles have all fields in PubMed
- **Check**: Verify PMID exists and has expected metadata

## Examples

See `examples/pubmed_example.py` for a complete working example demonstrating:
- Rate limiter configuration
- Query building
- Searching and fetching
- Processing results
- Statistics tracking

## API Reference

See [API.md](API.md) for detailed API documentation including:
- All methods and parameters
- Return types
- Code examples
- Data models

## License

MIT License - see [LICENSE](LICENSE) file for details.
