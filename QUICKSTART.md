# Quick Start Guide

## Installation

### 1. Clone and Setup

```bash
git clone <repository-url>
cd topic-understanding-service
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Or install as a package:

```bash
pip install -e .
```

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set your OpenAI API key:

```
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4
```

## Basic Usage

### Command Line

Analyze a topic from the command line:

```bash
python -m src.main "深度学习在医学图像分析中的应用"
```

Or run interactively:

```bash
python -m src.main
```

### Python API

```python
from src.services.topic_service import TopicUnderstandingService
import uuid

# Initialize service
service = TopicUnderstandingService()

# Analyze a topic
topic = "深度学习在医学图像分析中的应用"
session_id = str(uuid.uuid4())

result = service.analyze_topic(topic, session_id)

# Access results
print("Keywords (Chinese):", result.keywords.chinese_keywords)
print("Keywords (English):", result.keywords.english_keywords)
print("Main Concept:", result.concepts.main_concept)
print("Translations:", [t.translated_text for t in result.translations])
```

## Example Workflows

### 1. Full Topic Analysis

```python
from src.services.topic_service import TopicUnderstandingService
import uuid

service = TopicUnderstandingService()

# Analyze topic
result = service.analyze_topic(
    topic="人工智能在金融风险预测中的应用",
    session_id=str(uuid.uuid4())
)

# Print summary
print(f"Topic: {result.original_topic}")
print(f"Keywords: {', '.join(result.keywords.chinese_keywords)}")
print(f"Query Variants: {len(result.query_variants)}")
```

### 2. Keyword Extraction Only

```python
from src.services.keyword_service import KeywordExtractionService

service = KeywordExtractionService()

keywords = service.extract_keywords("区块链技术在供应链管理中的应用")

print("Chinese Keywords:", keywords.chinese_keywords)
print("English Keywords:", keywords.english_keywords)
```

### 3. Translation Service

```python
from src.services.translation_service import TranslationService

service = TranslationService()

# Single translation
translation = service.translate_topic("机器学习在自然语言处理中的应用")
print(f"Translation: {translation.translated_text}")
print(f"Quality Score: {translation.quality_score}")

# Multiple alternatives
alternatives = service.generate_alternative_translations(
    "机器学习在自然语言处理中的应用",
    num_alternatives=3
)
for i, alt in enumerate(alternatives, 1):
    print(f"{i}. {alt.translated_text} ({alt.quality_score:.2f})")
```

### 4. Query Generation

```python
from src.services.keyword_service import KeywordExtractionService
from src.services.query_service import QueryGenerationService

keyword_service = KeywordExtractionService()
query_service = QueryGenerationService()

topic = "深度学习在医学图像分析中的应用"
keywords = keyword_service.extract_keywords(topic)

queries = query_service.generate_queries(topic, keywords, num_variants=10)

for query in queries:
    print(f"[{query.language}] {query.query_text}")
```

### 5. Session Storage and Retrieval

```python
from src.services.topic_service import TopicUnderstandingService
from src.storage.session_store import SessionStore
import uuid

service = TopicUnderstandingService()
store = SessionStore()

# Analyze and store
session_id = str(uuid.uuid4())
result = service.analyze_topic("深度学习研究", session_id)

# Retrieve later
retrieved = store.get_analysis_result(session_id)
print(f"Retrieved topic: {retrieved.original_topic}")

# List all sessions
sessions = store.list_sessions()
print(f"Total sessions: {len(sessions)}")
```

## Running Examples

The repository includes example scripts:

```bash
python examples/basic_usage.py
```

This will run through multiple examples demonstrating different features.

## Running Tests

```bash
# Run all tests
python -m unittest discover tests

# Run specific test file
python -m unittest tests.test_session_store

# Run specific test
python -m unittest tests.test_models.TestModels.test_keyword_extraction
```

## Common Use Cases

### Research Paper Search

```python
# Analyze research topic
topic = "深度学习在医学图像分析中的应用"
result = service.analyze_topic(topic, session_id)

# Use query variants for comprehensive search
for query in result.query_variants:
    # Use query.query_text in your search engine
    print(f"Search with: {query.query_text}")
```

### Academic Database Queries

```python
# Get bilingual queries for cross-language search
chinese_queries = [q for q in result.query_variants if q.language == "zh"]
english_queries = [q for q in result.query_variants if q.language == "en"]

# Search Chinese databases
for query in chinese_queries:
    # Search in CNKI, Wanfang, etc.
    pass

# Search international databases
for query in english_queries:
    # Search in PubMed, IEEE, etc.
    pass
```

### Research Direction Planning

```python
# Analyze research directions
result = service.analyze_topic(topic, session_id)

for direction in result.research_directions:
    print(f"\nDirection: {direction.direction}")
    print(f"Focus Areas: {', '.join(direction.focus_areas)}")
    if direction.methodology:
        print(f"Methodology: {direction.methodology}")
```

## Configuration Options

### Using Redis for Storage

Edit `.env`:

```
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
SESSION_EXPIRY_SECONDS=86400
```

Enable Redis in code:

```python
from src.storage.session_store import SessionStore

# Use Redis storage
store = SessionStore(use_redis=True)
```

### Changing LLM Model

Edit `.env`:

```
OPENAI_MODEL=gpt-3.5-turbo  # Faster, cheaper
# or
OPENAI_MODEL=gpt-4          # More accurate
```

## Troubleshooting

### OpenAI API Key Error

```
Error: Configuration is invalid. Please check your .env file.
```

**Solution**: Make sure `.env` file exists and contains valid `OPENAI_API_KEY`.

### Redis Connection Error

```
Redis not available, falling back to in-memory storage
```

**Solution**: This is expected if Redis is not installed. The system automatically falls back to in-memory storage. Install Redis if you need persistent storage:

```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# macOS
brew install redis
```

### JSON Parsing Errors

The system has fallback mechanisms for JSON parsing errors. If you see warnings, the service will still return results using alternative parsing methods.

## Next Steps

- Read [API.md](API.md) for detailed API documentation
- Read [ARCHITECTURE.md](ARCHITECTURE.md) for system architecture
- Explore `examples/` directory for more usage patterns
- Check `tests/` directory for testing examples

## Support

For issues and questions, please refer to the documentation or create an issue in the repository.
