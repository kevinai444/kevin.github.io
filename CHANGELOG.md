# Changelog

All notable changes to this project will be documented in this file.

## [1.1.0] - 2024-01-15

### Added
- **PubMed E-utilities Client**: Complete async client for PubMed API access
  - AsyncRateLimiter: Token bucket algorithm enforcing ≤3 requests/second
  - ESearchClient: PMID retrieval with advanced query building
  - EFetchClient: Batch article metadata fetching (up to 200 PMIDs)
  - QueryBuilder: Complex queries with boolean operators (AND, OR, NOT) and field selection
  
### Features

#### Rate Limiting
- Token bucket algorithm with configurable rate (default: 3 req/sec)
- Support for NCBI API key with 10 req/sec rate
- Automatic request queueing when rate limit reached
- Built-in statistics tracking (total, allowed, throttled requests)
- Context manager support for rate-limited operations

#### Query Building
- Fluent interface for building complex queries
- Boolean operators: AND, OR, NOT
- Field-specific searches (Title, Abstract, MeSH Terms, etc.)
- Query chaining for sophisticated searches

#### Article Metadata Extraction
- Comprehensive XML parsing of PubMed articles
- Authors with affiliations
- Journal information (title, ISO abbreviation, ISSN)
- Publication details (date, volume, issue, pages)
- Identifiers (DOI, PMC ID)
- MeSH terms with major topic indicators
- Article types and classifications
- Language and country information

#### Error Handling
- Automatic retry with exponential backoff
- HTTP 429 handling with Retry-After header support
- Configurable timeouts and max retries
- XML validation and error recovery
- Comprehensive logging for debugging

### Testing
- 13 rate limiter tests covering all scenarios
- 16 PubMed client tests for search and fetch
- 3 integration tests for complete workflows
- Mock-based testing for reliable CI/CD
- 42 total tests passing

### Documentation
- PUBMED_CLIENT.md: Comprehensive PubMed client guide
- Updated API.md with PubMed API documentation
- Updated README.md with PubMed usage examples
- Added configuration examples for .env
- Example script: examples/pubmed_example.py

### Dependencies
- Added aiohttp>=3.9.0 for async HTTP requests
- Added lxml>=4.9.0 for XML parsing
- Added pytest-asyncio>=0.21.0 for async testing

## [1.0.0] - 2024-01-01

### Added
- Initial release of Topic Understanding and Preprocessing Module
- LLM-powered topic analysis service for Chinese research topics
- Keyword extraction service (3-5 core terms, bilingual)
- High-quality bilingual translation pipeline (Chinese-English)
- Diversified search query generation with synonyms and related terms
- Concept extraction and research direction analysis
- Session storage for intermediate results (in-memory and Redis)
- Comprehensive data models using Pydantic
- Prompt template documentation and tracking
- Command-line interface for topic analysis
- Example scripts and usage patterns
- Unit tests for core functionality
- Complete API documentation
- Architecture documentation
- Quick start guide

### Features

#### Topic Analysis
- Complete topic understanding pipeline
- Orchestrates all sub-services
- Stores results linked to session ID

#### Keyword Extraction
- Extracts 3-5 core Chinese keywords
- Automatic English translation
- Importance-based ranking

#### Concept Extraction
- Main concept identification
- Sub-concept extraction
- Technical term recognition
- Research direction analysis with focus areas

#### Translation Service
- Primary high-quality translation
- Alternative translation generation
- Quality score self-assessment
- Academic terminology handling

#### Query Generation
- Synonym variants
- Query expansion with related terms
- Both Chinese and English queries
- 10+ diversified variants per topic

#### Session Storage
- In-memory storage (default)
- Redis storage support (optional)
- Session lifecycle management
- Configurable TTL for Redis

#### Data Models
- Strongly typed with Pydantic
- Validation and serialization
- JSON-compatible
- Comprehensive field documentation

### Technical Details

#### LLM Integration
- OpenAI GPT-4 support (default)
- Configurable models and parameters
- Structured prompt engineering
- Fallback mechanisms for errors

#### Configuration
- Environment-based configuration
- Validation on startup
- Redis connection pooling
- Flexible deployment options

#### Error Handling
- Graceful degradation
- Automatic fallbacks
- Comprehensive logging
- JSON parsing resilience

### Documentation
- README with overview and features
- QUICKSTART guide for rapid onboarding
- API documentation with examples
- ARCHITECTURE documentation with diagrams
- Example scripts demonstrating usage
- Inline code documentation

### Testing
- Unit tests for data models
- Unit tests for session storage
- Example-based integration testing
- Test fixtures and utilities

### Development Tools
- Makefile for common tasks
- Development requirements
- Git ignore configuration
- Setup script for package installation

## Future Roadmap

### Planned for 2.0.0
- Async processing support
- Result caching for duplicate topics
- Batch processing capabilities
- Additional LLM provider support (Azure, Anthropic)
- Enhanced NLP validation
- Multi-language support beyond Chinese-English
- Quality metrics and monitoring
- Performance optimizations
- Webhook support for notifications

### Under Consideration
- Web API/REST interface
- Frontend dashboard
- Advanced query optimization
- Knowledge graph integration
- Custom model fine-tuning support
- Collaborative filtering
- A/B testing framework for prompts
