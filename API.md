# API Documentation

## Core Services API

### TopicUnderstandingService

Main service for comprehensive topic analysis.

#### Methods

##### `analyze_topic(topic: str, session_id: str) -> TopicAnalysisResult`

Performs complete analysis of a Chinese research topic.

**Parameters:**
- `topic` (str): Chinese research topic to analyze
- `session_id` (str): Unique session identifier for storing results

**Returns:**
- `TopicAnalysisResult`: Complete analysis including keywords, concepts, translations, and queries

**Example:**
```python
from src.services.topic_service import TopicUnderstandingService
import uuid

service = TopicUnderstandingService()
topic = "深度学习在医学图像分析中的应用"
session_id = str(uuid.uuid4())

result = service.analyze_topic(topic, session_id)
print(f"Keywords: {result.keywords.chinese_keywords}")
```

##### `get_analysis_result(session_id: str) -> Optional[TopicAnalysisResult]`

Retrieves previously stored analysis result.

**Parameters:**
- `session_id` (str): Session identifier

**Returns:**
- `TopicAnalysisResult` or `None`: Stored analysis result

**Example:**
```python
result = service.get_analysis_result("session-123")
if result:
    print(f"Topic: {result.original_topic}")
```

---

### KeywordExtractionService

Service for extracting core keywords from topics.

#### Methods

##### `extract_keywords(topic: str) -> KeywordExtraction`

Extracts 3-5 core keywords in both Chinese and English.

**Parameters:**
- `topic` (str): Chinese research topic

**Returns:**
- `KeywordExtraction`: Object containing Chinese and English keywords

**Example:**
```python
from src.services.keyword_service import KeywordExtractionService

service = KeywordExtractionService()
keywords = service.extract_keywords("深度学习在医学图像分析中的应用")

print("Chinese:", keywords.chinese_keywords)
print("English:", keywords.english_keywords)
```

---

### ConceptExtractionService

Service for extracting concepts and analyzing research directions.

#### Methods

##### `extract_concepts(topic: str) -> ConceptExtraction`

Extracts main concept, sub-concepts, and technical terms.

**Parameters:**
- `topic` (str): Chinese research topic

**Returns:**
- `ConceptExtraction`: Structured concept information

**Example:**
```python
from src.services.concept_service import ConceptExtractionService

service = ConceptExtractionService()
concepts = service.extract_concepts("深度学习在医学图像分析中的应用")

print("Main Concept:", concepts.main_concept)
print("Sub-concepts:", concepts.sub_concepts)
print("Technical Terms:", concepts.technical_terms)
```

##### `analyze_research_directions(topic: str, concepts: ConceptExtraction) -> List[ResearchDirection]`

Analyzes potential research directions based on topic and concepts.

**Parameters:**
- `topic` (str): Chinese research topic
- `concepts` (ConceptExtraction): Previously extracted concepts

**Returns:**
- `List[ResearchDirection]`: List of research directions with focus areas

**Example:**
```python
directions = service.analyze_research_directions(topic, concepts)
for direction in directions:
    print(f"Direction: {direction.direction}")
    print(f"Focus Areas: {direction.focus_areas}")
```

---

### TranslationService

Service for high-quality bilingual translation.

#### Methods

##### `translate_topic(chinese_text: str) -> BilingualTranslation`

Translates Chinese text to English with quality scoring.

**Parameters:**
- `chinese_text` (str): Chinese text to translate

**Returns:**
- `BilingualTranslation`: Translation with quality score

**Example:**
```python
from src.services.translation_service import TranslationService

service = TranslationService()
translation = service.translate_topic("深度学习在医学图像分析中的应用")

print("Original:", translation.original_text)
print("Translated:", translation.translated_text)
print("Quality:", translation.quality_score)
```

##### `generate_alternative_translations(chinese_text: str, num_alternatives: int = 3) -> List[BilingualTranslation]`

Generates multiple alternative translations.

**Parameters:**
- `chinese_text` (str): Chinese text to translate
- `num_alternatives` (int): Number of alternatives to generate (default: 3)

**Returns:**
- `List[BilingualTranslation]`: List of alternative translations

**Example:**
```python
translations = service.generate_alternative_translations("深度学习", num_alternatives=3)
for i, trans in enumerate(translations, 1):
    print(f"{i}. {trans.translated_text} (Quality: {trans.quality_score})")
```

---

### QueryGenerationService

Service for generating diversified search queries.

#### Methods

##### `generate_queries(topic: str, keywords: KeywordExtraction, num_variants: int = 10) -> List[QueryVariant]`

Generates diversified search query variants.

**Parameters:**
- `topic` (str): Chinese research topic
- `keywords` (KeywordExtraction): Extracted keywords
- `num_variants` (int): Number of query variants to generate (default: 10)

**Returns:**
- `List[QueryVariant]`: List of query variants with metadata

**Example:**
```python
from src.services.query_service import QueryGenerationService

service = QueryGenerationService()
queries = service.generate_queries(topic, keywords, num_variants=10)

for query in queries:
    print(f"[{query.language}] [{query.variant_type}] {query.query_text}")
```

##### `generate_focused_queries(keywords: List[str], language: str = "zh") -> List[QueryVariant]`

Generates focused queries from specific keywords.

**Parameters:**
- `keywords` (List[str]): List of keywords
- `language` (str): Language code ("zh" or "en")

**Returns:**
- `List[QueryVariant]`: List of focused queries

---

## Storage API

### SessionStore

Service for managing session data and analysis results.

#### Methods

##### `save_analysis_result(session_id: str, result: TopicAnalysisResult) -> bool`

Saves analysis result to session storage.

**Parameters:**
- `session_id` (str): Unique session identifier
- `result` (TopicAnalysisResult): Analysis result to store

**Returns:**
- `bool`: True if successful

**Example:**
```python
from src.storage.session_store import SessionStore

store = SessionStore()
success = store.save_analysis_result(session_id, result)
```

##### `get_session_data(session_id: str) -> Optional[SessionData]`

Retrieves complete session data.

**Parameters:**
- `session_id` (str): Session identifier

**Returns:**
- `SessionData` or `None`: Complete session information

##### `get_analysis_result(session_id: str) -> Optional[TopicAnalysisResult]`

Retrieves only the analysis result from session.

**Parameters:**
- `session_id` (str): Session identifier

**Returns:**
- `TopicAnalysisResult` or `None`: Analysis result

##### `update_session_status(session_id: str, status: str) -> bool`

Updates session status.

**Parameters:**
- `session_id` (str): Session identifier
- `status` (str): New status ("pending", "processing", "completed", "failed")

**Returns:**
- `bool`: True if successful

##### `delete_session(session_id: str) -> bool`

Deletes a session.

**Parameters:**
- `session_id` (str): Session identifier

**Returns:**
- `bool`: True if successful

##### `list_sessions() -> List[str]`

Lists all session IDs.

**Returns:**
- `List[str]`: List of session identifiers

##### `clear_all_sessions() -> bool`

Clears all sessions (use with caution).

**Returns:**
- `bool`: True if successful

---

## Data Models

### TopicAnalysisResult

Complete analysis result structure.

**Fields:**
- `session_id` (str): Session identifier
- `original_topic` (str): Original Chinese topic
- `timestamp` (datetime): Analysis timestamp
- `keywords` (KeywordExtraction): Extracted keywords
- `concepts` (ConceptExtraction): Extracted concepts
- `research_directions` (List[ResearchDirection]): Research directions
- `translations` (List[BilingualTranslation]): Translations
- `query_variants` (List[QueryVariant]): Query variants
- `prompt_templates` (List[PromptTemplate]): Prompts used
- `metadata` (Dict[str, Any]): Additional metadata

### KeywordExtraction

**Fields:**
- `chinese_keywords` (List[str]): Chinese keywords (3-5)
- `english_keywords` (List[str]): English keywords (3-5)

### ConceptExtraction

**Fields:**
- `main_concept` (str): Main research concept
- `sub_concepts` (List[str]): Sub-concepts
- `technical_terms` (List[str]): Technical terms

### ResearchDirection

**Fields:**
- `direction` (str): Research direction description
- `focus_areas` (List[str]): Specific focus areas
- `methodology` (Optional[str]): Suggested methodology

### BilingualTranslation

**Fields:**
- `original_text` (str): Original Chinese text
- `translated_text` (str): English translation
- `quality_score` (Optional[float]): Quality score (0-1)

### QueryVariant

**Fields:**
- `query_text` (str): Search query text
- `language` (str): Language code ("zh" or "en")
- `variant_type` (str): Variant type ("synonym", "expansion", "related", etc.)

### SessionData

**Fields:**
- `session_id` (str): Session identifier
- `created_at` (datetime): Creation timestamp
- `updated_at` (datetime): Last update timestamp
- `analysis_result` (Optional[TopicAnalysisResult]): Analysis result
- `status` (str): Session status

---

## Error Handling

All services handle errors gracefully:
- LLM API failures: Return partial results or fallback methods
- JSON parsing errors: Attempt text-based parsing
- Storage failures: Log errors and return appropriate status

---

## Usage Patterns

### Complete Pipeline

```python
from src.services.topic_service import TopicUnderstandingService
import uuid

service = TopicUnderstandingService()
topic = "深度学习在医学图像分析中的应用"
session_id = str(uuid.uuid4())

result = service.analyze_topic(topic, session_id)
```

### Individual Services

```python
from src.services.keyword_service import KeywordExtractionService
from src.services.translation_service import TranslationService

keyword_service = KeywordExtractionService()
translation_service = TranslationService()

keywords = keyword_service.extract_keywords(topic)
translation = translation_service.translate_topic(topic)
```

### Session Management

```python
from src.storage.session_store import SessionStore

store = SessionStore()

store.update_session_status(session_id, "processing")
result = service.analyze_topic(topic, session_id)
retrieved = store.get_analysis_result(session_id)
```

---

## PubMed E-utilities API

### AsyncRateLimiter

Token bucket rate limiter for strict rate control.

#### Methods

##### `__init__(rate: float = 3.0, burst: Optional[int] = None)`

Initialize the rate limiter.

**Parameters:**
- `rate` (float): Maximum requests per second (default: 3.0)
- `burst` (Optional[int]): Maximum burst size (default: same as rate)

**Example:**
```python
from src.services.pubmed import AsyncRateLimiter

limiter = AsyncRateLimiter(rate=3.0, burst=5)
```

##### `async acquire(tokens: int = 1) -> None`

Acquire tokens, blocking if necessary.

**Parameters:**
- `tokens` (int): Number of tokens to acquire

**Example:**
```python
await limiter.acquire()
await limiter.acquire(tokens=3)
```

##### `async try_acquire(tokens: int = 1) -> bool`

Try to acquire tokens without blocking.

**Returns:**
- `bool`: True if tokens were acquired, False otherwise

##### `get_stats() -> RateLimiterStats`

Get statistics about the rate limiter.

**Returns:**
- `RateLimiterStats`: Statistics including total requests, throttled requests, etc.

---

### ESearchClient

PubMed ESearch client for PMID retrieval.

#### Methods

##### `__init__(rate_limiter, api_key, email, max_retries, timeout)`

Initialize the ESearch client.

**Parameters:**
- `rate_limiter` (Optional[AsyncRateLimiter]): Rate limiter instance
- `api_key` (Optional[str]): NCBI API key for higher rate limits
- `email` (Optional[str]): Contact email (required by NCBI)
- `max_retries` (int): Maximum retries for failed requests (default: 3)
- `timeout` (int): Request timeout in seconds (default: 30)

**Example:**
```python
from src.services.pubmed import ESearchClient, AsyncRateLimiter

limiter = AsyncRateLimiter(rate=3.0)
client = ESearchClient(
    rate_limiter=limiter,
    email="your@email.com"
)
```

##### `create_query_builder() -> QueryBuilder`

Create a new query builder instance.

**Returns:**
- `QueryBuilder`: Query builder for complex queries

##### `async search(query, retmax, retstart, sort, use_history) -> ESearchResult`

Search PubMed for articles.

**Parameters:**
- `query` (str): Search query
- `retmax` (int): Maximum PMIDs to return (default: 20)
- `retstart` (int): Starting index for pagination (default: 0)
- `sort` (Optional[str]): Sort order (e.g., 'relevance', 'pub_date')
- `use_history` (bool): Use NCBI history server (default: False)

**Returns:**
- `ESearchResult`: Search results with PMIDs and metadata

**Example:**
```python
result = await client.search(
    query="cancer AND therapy",
    retmax=50,
    sort="relevance"
)
print(f"Found {result.count} articles")
print(f"PMIDs: {result.pmids}")
```

---

### EFetchClient

PubMed EFetch client for fetching article metadata.

#### Methods

##### `__init__(rate_limiter, api_key, email, max_retries, timeout)`

Initialize the EFetch client.

**Parameters:**
- `rate_limiter` (Optional[AsyncRateLimiter]): Rate limiter instance
- `api_key` (Optional[str]): NCBI API key
- `email` (Optional[str]): Contact email
- `max_retries` (int): Maximum retries (default: 3)
- `timeout` (int): Request timeout in seconds (default: 60)

##### `async fetch(pmids, batch_size) -> List[ArticleMetadata]`

Fetch article metadata for PMIDs.

**Parameters:**
- `pmids` (List[str]): List of PubMed IDs
- `batch_size` (Optional[int]): Batch size (default: 200, max: 200)

**Returns:**
- `List[ArticleMetadata]`: List of article metadata

**Example:**
```python
from src.services.pubmed import EFetchClient

client = EFetchClient(email="your@email.com")
articles = await client.fetch(["12345678", "87654321"])

for article in articles:
    print(f"Title: {article.title}")
    print(f"Authors: {[a.last_name for a in article.authors]}")
    print(f"DOI: {article.doi}")
    print(f"MeSH: {[m.descriptor_name for m in article.mesh_terms]}")
```

---

### QueryBuilder

Build complex PubMed queries with boolean operators.

#### Methods

##### `add_term(term: str, field: Optional[str]) -> QueryBuilder`

Add a search term.

**Parameters:**
- `term` (str): Search term
- `field` (Optional[str]): Field to search (e.g., "Title", "Abstract")

##### `add_and(term: str, field: Optional[str]) -> QueryBuilder`

Add term with AND operator.

##### `add_or(term: str, field: Optional[str]) -> QueryBuilder`

Add term with OR operator.

##### `add_not(term: str, field: Optional[str]) -> QueryBuilder`

Add term with NOT operator.

##### `build() -> str`

Build the final query string.

**Example:**
```python
from src.models.pubmed_models import QueryBuilder

builder = QueryBuilder()
query = (builder
    .add_term("deep learning", field="Title")
    .add_and("medical imaging", field="Abstract")
    .add_or("radiology", field="MeSH Terms")
    .add_not("review", field="Publication Type")
    .build())
```

---

## Complete PubMed Workflow Example

```python
import asyncio
from src.services.pubmed import AsyncRateLimiter, ESearchClient, EFetchClient

async def search_and_fetch():
    limiter = AsyncRateLimiter(rate=3.0)
    
    esearch = ESearchClient(
        rate_limiter=limiter,
        email="your@email.com"
    )
    
    efetch = EFetchClient(
        rate_limiter=limiter,
        email="your@email.com"
    )
    
    builder = esearch.create_query_builder()
    query = (builder
        .add_term("cancer", field="Title")
        .add_and("treatment")
        .build())
    
    search_result = await esearch.search(query, retmax=10)
    
    articles = await efetch.fetch(search_result.pmids)
    
    for article in articles:
        print(f"{article.title} - {article.journal}")
    
    stats = limiter.get_stats()
    print(f"Total requests: {stats.total_requests}")

asyncio.run(search_and_fetch())
```
