# arXiv API Query Pipeline

A Python library for querying the arXiv API with support for fielded searches, pagination, and comprehensive error handling.

## Features

- **Query Builder**: Flexible query construction with support for:
  - Title searches (`ti:`)
  - Abstract searches (`abs:`)
  - Author searches (`au:`)
  - Category searches (`cat:`)
  - Pagination up to 100 results per call

- **Async HTTP Client**: Robust client implementation with:
  - Exponential backoff retry logic
  - Configurable timeouts
  - Automatic session management
  - Context manager support

- **XML Parsing**: Extracts comprehensive arXiv metadata:
  - Paper ID, title, abstract
  - Authors and categories
  - Publication and update dates
  - PDF URLs, DOIs, journal references
  - Comments and primary categories

- **Unified Schema**: Maps responses to a standardized `LiteratureRecord` model

- **Metrics & Error Tracking**: Captures request metrics and errors via `ArxivMetrics`

## Installation

```bash
pip install -e .
```

For development:

```bash
pip install -e ".[dev]"
```

## Usage

### Basic Search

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
            print(f"Authors: {', '.join(record.authors)}")
            print(f"Categories: {', '.join(record.categories)}")
            print()

asyncio.run(main())
```

### Advanced Query Building

```python
from arxiv_query import ArxivClient, QueryBuilder

async def main():
    builder = QueryBuilder()
    builder.with_title("machine learning") \
           .with_category("cs.AI") \
           .with_pagination(start=0, max_results=50)
    
    async with ArxivClient() as client:
        records, metrics = await client.query(builder)
        
        print(f"Total results: {metrics.total_results}")
        print(f"Retrieved: {metrics.results_returned}")
        print(f"Request duration: {metrics.request_duration_ms:.2f}ms")

asyncio.run(main())
```

### Pagination Example

```python
from arxiv_query import ArxivClient, QueryBuilder

async def fetch_all_results(query_term, max_total=200):
    results = []
    start = 0
    batch_size = 100
    
    async with ArxivClient() as client:
        while start < max_total:
            builder = QueryBuilder()
            builder.with_title(query_term) \
                   .with_pagination(start=start, max_results=batch_size)
            
            records, metrics = await client.query(builder)
            
            if not records:
                break
            
            results.extend(records)
            start += len(records)
            
            if metrics.has_errors():
                print(f"Errors: {metrics.errors}")
                break
    
    return results
```

## Testing

Run the test suite:

```bash
pytest
```

With coverage:

```bash
pytest --cov=arxiv_query --cov-report=term-missing
```

## API Reference

### `QueryBuilder`

Constructs arXiv API queries with fielded search support.

**Methods:**
- `with_title(title: str)` - Add title search term
- `with_abstract(abstract: str)` - Add abstract search term
- `with_author(author: str)` - Add author search term
- `with_category(category: str)` - Add category search term
- `with_pagination(start: int, max_results: int)` - Configure pagination
- `build_url()` - Build complete API URL
- `reset()` - Reset all parameters

### `ArxivClient`

Async HTTP client for arXiv API requests.

**Methods:**
- `query(query_builder: QueryBuilder)` - Execute a query
- `search(title, abstract, author, category, start, max_results)` - Convenience search method
- `close()` - Close the HTTP session

### `LiteratureRecord`

Unified schema for arXiv metadata.

**Fields:**
- `id` - arXiv identifier
- `title` - Paper title
- `abstract` - Paper abstract
- `authors` - List of author names
- `categories` - List of arXiv categories
- `published` - Publication date
- `updated` - Last update date
- `pdf_url` - URL to PDF (optional)
- `doi` - Digital Object Identifier (optional)
- `journal_ref` - Journal reference (optional)
- `comment` - Author comment (optional)
- `primary_category` - Primary arXiv category (optional)

### `ArxivMetrics`

Metrics and error tracking for API calls.

**Fields:**
- `total_results` - Total matching results
- `results_returned` - Number of results in response
- `start_index` - Starting index of results
- `request_duration_ms` - Request duration in milliseconds
- `retry_count` - Number of retries performed
- `errors` - List of error messages

## License

MIT
