"""
Example usage of the arXiv query pipeline.

This script demonstrates how to use the ArxivClient to query the arXiv API
with various search parameters and pagination.
"""

import asyncio
from arxiv_query import ArxivClient, QueryBuilder


async def basic_search_example():
    """Demonstrate basic search functionality."""
    print("=== Basic Search Example ===\n")
    
    async with ArxivClient() as client:
        records, metrics = await client.search(
            title="quantum computing",
            max_results=5
        )
        
        print(f"Found {metrics.total_results} total results")
        print(f"Retrieved {len(records)} records\n")
        
        for record in records:
            print(f"ID: {record.id}")
            print(f"Title: {record.title}")
            print(f"Authors: {', '.join(record.authors)}")
            print(f"Categories: {', '.join(record.categories)}")
            print(f"Published: {record.published.strftime('%Y-%m-%d')}")
            if record.pdf_url:
                print(f"PDF: {record.pdf_url}")
            print("-" * 80)
            print()


async def advanced_query_example():
    """Demonstrate advanced query building with multiple fields."""
    print("\n=== Advanced Query Example ===\n")
    
    builder = QueryBuilder()
    builder.with_title("neural networks") \
           .with_category("cs.AI") \
           .with_pagination(start=0, max_results=3)
    
    async with ArxivClient() as client:
        records, metrics = await client.query(builder)
        
        print(f"Query: {builder.build_search_query()}")
        print(f"Total results: {metrics.total_results}")
        print(f"Request duration: {metrics.request_duration_ms:.2f}ms\n")
        
        for i, record in enumerate(records, 1):
            print(f"{i}. {record.title}")
            print(f"   Primary category: {record.primary_category}")
            print()


async def pagination_example():
    """Demonstrate pagination to retrieve multiple batches of results."""
    print("\n=== Pagination Example ===\n")
    
    search_term = "machine learning"
    batch_size = 10
    max_batches = 3
    
    all_records = []
    
    async with ArxivClient() as client:
        for batch in range(max_batches):
            start_index = batch * batch_size
            
            builder = QueryBuilder()
            builder.with_abstract(search_term) \
                   .with_pagination(start=start_index, max_results=batch_size)
            
            records, metrics = await client.query(builder)
            
            print(f"Batch {batch + 1}: Retrieved {len(records)} records "
                  f"(start={start_index}, total={metrics.total_results})")
            
            if not records:
                print("No more results available")
                break
            
            all_records.extend(records)
            
            if metrics.has_errors():
                print(f"Errors encountered: {metrics.errors}")
                break
    
    print(f"\nTotal records retrieved: {len(all_records)}")


async def error_handling_example():
    """Demonstrate error handling and metrics."""
    print("\n=== Error Handling Example ===\n")
    
    async with ArxivClient() as client:
        records, metrics = await client.search(
            title="nonexistentquery12345xyz",
            max_results=10
        )
        
        print(f"Results: {len(records)}")
        print(f"Total available: {metrics.total_results}")
        print(f"Has errors: {metrics.has_errors()}")
        
        if metrics.has_errors():
            print(f"Errors: {metrics.errors}")


async def main():
    """Run all examples."""
    try:
        await basic_search_example()
        await advanced_query_example()
        await pagination_example()
        await error_handling_example()
    except Exception as e:
        print(f"Error running examples: {e}")


if __name__ == "__main__":
    print("arXiv Query Pipeline Examples")
    print("=" * 80)
    asyncio.run(main())
