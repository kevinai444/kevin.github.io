"""
Example usage of PubMed E-utilities client with rate limiting.

This example demonstrates:
1. Creating a rate-limited ESearch client
2. Building complex queries with boolean operators
3. Searching for PMIDs
4. Fetching article metadata
5. Processing and displaying results
"""

import asyncio
import logging
from src.services.pubmed import AsyncRateLimiter, ESearchClient, EFetchClient
from src.config import config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


async def main():
    print("=" * 80)
    print("PubMed E-utilities Client Example")
    print("=" * 80)
    
    rate_limiter = AsyncRateLimiter(rate=config.PUBMED_RATE_LIMIT)
    
    esearch_client = ESearchClient(
        rate_limiter=rate_limiter,
        api_key=config.NCBI_API_KEY if config.NCBI_API_KEY else None,
        email=config.NCBI_EMAIL if config.NCBI_EMAIL else None
    )
    
    efetch_client = EFetchClient(
        rate_limiter=rate_limiter,
        api_key=config.NCBI_API_KEY if config.NCBI_API_KEY else None,
        email=config.NCBI_EMAIL if config.NCBI_EMAIL else None
    )
    
    print("\n1. Building a complex query with QueryBuilder")
    print("-" * 80)
    
    builder = esearch_client.create_query_builder()
    query = (builder
             .add_term("deep learning", field="Title")
             .add_and("medical imaging", field="Abstract")
             .add_not("review", field="Publication Type")
             .build())
    
    print(f"Query: {query}")
    
    print("\n2. Searching PubMed for articles")
    print("-" * 80)
    
    search_result = await esearch_client.search(
        query=query,
        retmax=10,
        sort="relevance"
    )
    
    print(f"Total results: {search_result.count}")
    print(f"Retrieved: {len(search_result.pmids)} PMIDs")
    print(f"Query translation: {search_result.query_translation}")
    print(f"PMIDs: {', '.join(search_result.pmids[:5])}...")
    
    if not search_result.pmids:
        print("\nNo results found. Trying a simpler query...")
        
        search_result = await esearch_client.search(
            query="cancer AND therapy",
            retmax=5
        )
        print(f"Total results: {search_result.count}")
        print(f"Retrieved: {len(search_result.pmids)} PMIDs")
    
    if search_result.pmids:
        print("\n3. Fetching article metadata")
        print("-" * 80)
        
        pmids_to_fetch = search_result.pmids[:3]
        articles = await efetch_client.fetch(pmids_to_fetch)
        
        print(f"Fetched {len(articles)} articles")
        
        print("\n4. Displaying article details")
        print("-" * 80)
        
        for i, article in enumerate(articles, 1):
            print(f"\nArticle {i}:")
            print(f"  PMID: {article.pmid}")
            print(f"  Title: {article.title[:80]}...")
            print(f"  Journal: {article.journal or 'N/A'}")
            print(f"  Date: {article.pub_date or 'N/A'}")
            print(f"  DOI: {article.doi or 'N/A'}")
            
            if article.authors:
                author_names = [
                    f"{a.last_name}, {a.fore_name or a.initials or ''}"
                    for a in article.authors[:3]
                ]
                print(f"  Authors: {'; '.join(author_names)}")
                if len(article.authors) > 3:
                    print(f"           ... and {len(article.authors) - 3} more")
            
            if article.mesh_terms:
                major_mesh = [m.descriptor_name for m in article.mesh_terms if m.major_topic]
                if major_mesh:
                    print(f"  Major MeSH: {', '.join(major_mesh[:3])}")
            
            if article.article_type:
                print(f"  Type: {', '.join(article.article_type[:2])}")
            
            if article.abstract:
                print(f"  Abstract: {article.abstract[:150]}...")
    
    print("\n5. Rate limiter statistics")
    print("-" * 80)
    
    stats = rate_limiter.get_stats()
    print(f"Total requests: {stats.total_requests}")
    print(f"Allowed requests: {stats.allowed_requests}")
    print(f"Throttled requests: {stats.throttled_requests}")
    print(f"Available tokens: {stats.available_tokens:.2f}")
    
    print("\n6. Testing batch fetching with larger dataset")
    print("-" * 80)
    
    large_search = await esearch_client.search(
        query="cancer",
        retmax=50
    )
    
    if len(large_search.pmids) > 10:
        print(f"Fetching {len(large_search.pmids[:20])} articles in batches...")
        batch_articles = await efetch_client.fetch(
            large_search.pmids[:20],
            batch_size=10
        )
        print(f"Successfully fetched {len(batch_articles)} articles")
    
    print("\n" + "=" * 80)
    print("Example completed successfully!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
