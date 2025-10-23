# arXiv Query Pipeline - Usage Guide

## Table of Contents
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Query Builder](#query-builder)
- [Async Client](#async-client)
- [Data Models](#data-models)
- [Error Handling](#error-handling)
- [Advanced Usage](#advanced-usage)

## Installation

```bash
# Install package
pip install -e .

# Install with development dependencies
pip install -e ".[dev]"
```

## Quick Start

```python
import asyncio
from arxiv_query import ArxivClient

async def main():
    async with ArxivClient() as client:
        records, metrics = await client.search(
            title="quantum computing",
            max_results=10
        )
        
        for record in records:
            print(f"{record.id}: {record.title}")

asyncio.run(main())
```

## Query Builder

### Basic Field Searches

```python
from arxiv_query import QueryBuilder

# Title search
builder = QueryBuilder().with_title("machine learning")

# Abstract search
builder = QueryBuilder().with_abstract("neural networks")

# Author search
builder = QueryBuilder().with_author("Einstein")

# Category search
builder = QueryBuilder().with_category("cs.AI")
```

### Combining Fields

```python
builder = QueryBuilder()
builder.with_title("quantum computing") \
       .with_author("Feynman") \
       .with_category("quant-ph")

# Generates: ti:"quantum computing"+AND+au:Feynman+AND+cat:quant-ph
query = builder.build_search_query()
```

### Pagination

```python
# Retrieve results 50-150
builder = QueryBuilder()
builder.with_title("artificial intelligence") \
       .with_pagination(start=50, max_results=100)

# Note: max_results is capped at 100 per API call
```

### Building URLs

```python
builder = QueryBuilder()
builder.with_title("physics") \
       .with_pagination(start=0, max_results=20)

url = builder.build_url()
# http://export.arxiv.org/api/query?search_query=ti%3Aphysics&start=0&max_results=20
```

### Resetting Builder

```python
builder = QueryBuilder()
builder.with_title("test").with_author("author")

# Reset to defaults
builder.reset()
```

## Async Client

### Context Manager (Recommended)

```python
async with ArxivClient() as client:
    records, metrics = await client.search(title="quantum")
```

### Manual Session Management

```python
client = ArxivClient()
try:
    records, metrics = await client.search(title="quantum")
finally:
    await client.close()
```

### Custom Timeout

```python
client = ArxivClient(timeout=60.0)  # 60 second timeout
```

### Query with Builder

```python
builder = QueryBuilder().with_title("physics")
async with ArxivClient() as client:
    records, metrics = await client.query(builder)
```

### Convenience Search Method

```python
async with ArxivClient() as client:
    records, metrics = await client.search(
        title="quantum computing",
        abstract="qubits",
        author="Nielsen",
        category="quant-ph",
        start=0,
        max_results=50
    )
```

## Data Models

### LiteratureRecord

The unified schema for arXiv metadata:

```python
@dataclass
class LiteratureRecord:
    # Required fields
    id: str                      # arXiv ID (e.g., "2301.00001v1")
    title: str                   # Paper title
    abstract: str                # Paper abstract
    authors: List[str]           # List of author names
    categories: List[str]        # arXiv categories
    published: datetime          # Publication date
    updated: datetime            # Last update date
    
    # Optional fields
    pdf_url: Optional[str]       # URL to PDF
    doi: Optional[str]           # Digital Object Identifier
    journal_ref: Optional[str]   # Journal reference
    comment: Optional[str]       # Author comments
    primary_category: Optional[str]  # Primary arXiv category
```

Example usage:

```python
async with ArxivClient() as client:
    records, _ = await client.search(title="quantum", max_results=1)
    record = records[0]
    
    print(f"ID: {record.id}")
    print(f"Title: {record.title}")
    print(f"Authors: {', '.join(record.authors)}")
    print(f"Published: {record.published.strftime('%Y-%m-%d')}")
    print(f"PDF: {record.pdf_url}")
    print(f"Categories: {', '.join(record.categories)}")
```

### ArxivMetrics

Tracks request metrics and errors:

```python
@dataclass
class ArxivMetrics:
    total_results: int          # Total matching results
    results_returned: int       # Number in this response
    start_index: int            # Starting index
    request_duration_ms: float  # Request duration
    retry_count: int            # Number of retries
    errors: List[str]           # Error messages
```

Example usage:

```python
async with ArxivClient() as client:
    records, metrics = await client.search(title="quantum")
    
    print(f"Found {metrics.total_results} total results")
    print(f"Retrieved {metrics.results_returned} records")
    print(f"Request took {metrics.request_duration_ms:.2f}ms")
    
    if metrics.has_errors():
        print(f"Errors: {metrics.errors}")
```

## Error Handling

### Checking for Errors

```python
async with ArxivClient() as client:
    records, metrics = await client.search(title="test")
    
    if metrics.has_errors():
        for error in metrics.errors:
            print(f"Error: {error}")
```

### Retry Behavior

The client automatically retries on:
- HTTP errors (status codes 5xx)
- Network timeouts
- Connection errors

Retry configuration:
- Maximum 3 attempts
- Exponential backoff: 1s, 2s, 4s (capped at 10s)

```python
# Retries are automatic
async with ArxivClient() as client:
    records, metrics = await client.search(title="quantum")
    # If the first attempt fails, it will retry up to 3 times
```

### Handling Empty Results

```python
async with ArxivClient() as client:
    records, metrics = await client.search(
        title="nonexistentquery12345xyz"
    )
    
    if not records:
        print("No results found")
    else:
        print(f"Found {len(records)} results")
```

## Advanced Usage

### Fetching Multiple Pages

```python
async def fetch_all_pages(search_term, max_total=500):
    all_records = []
    batch_size = 100
    start = 0
    
    async with ArxivClient() as client:
        while start < max_total:
            builder = QueryBuilder()
            builder.with_title(search_term) \
                   .with_pagination(start=start, max_results=batch_size)
            
            records, metrics = await client.query(builder)
            
            if not records or metrics.has_errors():
                break
            
            all_records.extend(records)
            start += len(records)
            
            # Check if we've retrieved all available results
            if start >= metrics.total_results:
                break
    
    return all_records
```

### Rate Limiting

ArXiv requests rate limiting (3 seconds between requests). Add delays:

```python
import asyncio

async def fetch_with_rate_limit():
    async with ArxivClient() as client:
        for i in range(3):
            records, metrics = await client.search(
                title="quantum",
                start=i * 100,
                max_results=100
            )
            
            print(f"Batch {i+1}: {len(records)} records")
            
            if i < 2:  # Don't wait after last request
                await asyncio.sleep(3)
```

### Filtering Results

```python
async with ArxivClient() as client:
    records, metrics = await client.search(
        category="cs.AI",
        max_results=100
    )
    
    # Filter by year
    recent = [r for r in records if r.published.year >= 2023]
    
    # Filter by keyword in abstract
    ml_papers = [r for r in records if "machine learning" in r.abstract.lower()]
    
    # Filter by author count
    multi_author = [r for r in records if len(r.authors) > 3]
```

### Extracting Specific Fields

```python
async with ArxivClient() as client:
    records, _ = await client.search(title="quantum computing", max_results=50)
    
    # Extract all author names
    all_authors = set()
    for record in records:
        all_authors.update(record.authors)
    
    # Extract all categories
    all_categories = set()
    for record in records:
        all_categories.update(record.categories)
    
    # Create citation list
    citations = [
        f"{', '.join(r.authors[:3])} et al. ({r.published.year}). {r.title}"
        for r in records
    ]
```

### Performance Monitoring

```python
async with ArxivClient() as client:
    times = []
    
    for i in range(5):
        records, metrics = await client.search(
            title="quantum",
            start=i * 10,
            max_results=10
        )
        
        times.append(metrics.request_duration_ms)
    
    print(f"Average request time: {sum(times) / len(times):.2f}ms")
    print(f"Min: {min(times):.2f}ms, Max: {max(times):.2f}ms")
```

## Testing

### Unit Tests

```bash
# Run all unit tests (skips integration tests)
pytest

# Run with coverage
pytest --cov=arxiv_query --cov-report=html

# Run specific test file
pytest tests/test_query_builder.py -v
```

### Integration Tests

```bash
# Run integration tests (makes real API calls)
pytest -m integration

# Run all tests including integration
pytest -m ""
```

### Using Fixtures in Tests

```python
from tests.fixtures import SAMPLE_ARXIV_RESPONSE
from arxiv_query.parser import ArxivXMLParser

def test_custom():
    records, metrics = ArxivXMLParser.parse_response(SAMPLE_ARXIV_RESPONSE)
    assert len(records) == 2
```
