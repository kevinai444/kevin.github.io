# Architecture Documentation

## Overview

The Topic Understanding and Preprocessing Module is designed to analyze Chinese research topics using LLM-powered services. It extracts concepts, keywords, generates bilingual translations, and creates diversified search queries.

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Topic Service                         │
│              (TopicUnderstandingService)                │
└─────────────────────┬───────────────────────────────────┘
                      │
          ┌───────────┴──────────┐
          │                      │
    ┌─────▼──────┐        ┌─────▼─────────┐
    │  Services  │        │    Storage    │
    └─────┬──────┘        └─────┬─────────┘
          │                     │
    ┌─────┴─────────────┐       │
    │                   │       │
┌───▼────┐  ┌──────▼───────┐   │   ┌────────────┐
│Keyword │  │  Concept     │   │   │  Session   │
│Service │  │  Service     │   └──►│   Store    │
└────────┘  └──────────────┘       └────────────┘
             ┌──────▼───────┐
             │ Translation  │
             │   Service    │
             └──────────────┘
             ┌──────▼───────┐
             │    Query     │
             │   Service    │
             └──────────────┘
```

## Core Components

### 1. Services Layer

#### TopicUnderstandingService
- **Purpose**: Main orchestrator for topic analysis
- **Responsibilities**:
  - Coordinate all sub-services
  - Manage analysis workflow
  - Store results in session storage
- **Key Methods**:
  - `analyze_topic(topic, session_id)`: Complete analysis pipeline
  - `get_analysis_result(session_id)`: Retrieve stored results

#### KeywordExtractionService
- **Purpose**: Extract 3-5 core keywords from topics
- **Features**:
  - Chinese keyword extraction
  - Automatic English translation
  - Importance ranking
- **LLM Prompts**: Structured for academic keyword identification

#### ConceptExtractionService
- **Purpose**: Extract concepts and research directions
- **Features**:
  - Main concept identification
  - Sub-concept extraction
  - Technical term recognition
  - Research direction analysis
- **Output**: Structured concept hierarchy

#### TranslationService
- **Purpose**: High-quality bilingual translation
- **Features**:
  - Primary translation with quality scoring
  - Alternative translation generation
  - Academic terminology handling
- **Quality Assurance**: Self-evaluated translation scores

#### QueryGenerationService
- **Purpose**: Generate diversified search queries
- **Features**:
  - Synonym variants
  - Query expansion
  - Related term queries
  - Both Chinese and English queries
- **Output**: 10+ query variants for comprehensive search

### 2. Storage Layer

#### SessionStore
- **Purpose**: Persist analysis results linked to sessions
- **Features**:
  - In-memory storage (default)
  - Redis storage (optional)
  - Session lifecycle management
  - Result retrieval by session ID
- **Data Persistence**: Results stored for downstream module access

#### Storage Implementations

**InMemorySessionStore**
- Fast, no external dependencies
- Suitable for development and single-instance deployments
- Data lost on restart

**RedisSessionStore**
- Distributed storage
- Session expiry support
- Production-ready
- Configurable TTL

### 3. Models Layer

#### Data Models (Pydantic)
- `KeywordExtraction`: Bilingual keyword lists
- `ConceptExtraction`: Concept hierarchy
- `ResearchDirection`: Research focus and methodology
- `BilingualTranslation`: Translation with quality score
- `QueryVariant`: Search query with metadata
- `PromptTemplate`: LLM prompt documentation
- `TopicAnalysisResult`: Complete analysis output
- `SessionData`: Session state and results

## Data Flow

```
1. User Input (Chinese Research Topic)
          ↓
2. Topic Analysis Request
          ↓
3. Parallel Processing:
   - Keyword Extraction → Keywords (CN + EN)
   - Concept Extraction → Concepts + Technical Terms
   - Research Direction Analysis → Focus Areas
          ↓
4. Sequential Processing:
   - Translation Service → Multiple Translations
   - Query Generation → Diversified Queries
          ↓
5. Result Compilation
   - Aggregate all results
   - Include prompt templates
   - Add metadata
          ↓
6. Session Storage
   - Save to SessionStore
   - Link to session_id
          ↓
7. Return Result + Store for Downstream
```

## LLM Integration

### Base LLM Service
- OpenAI GPT-4 (default)
- Configurable temperature and tokens
- Prompt template tracking
- Error handling and fallbacks

### Prompt Engineering
Each service maintains documented prompts:
- Clear, structured instructions
- JSON output format specification
- Academic domain focus
- Quality requirements

### Prompt Templates
All prompts used are documented in the analysis result:
- Template name
- Content
- Usage description
- Enables reproducibility and auditing

## Session Management

### Session Lifecycle
1. **Creation**: New session on topic analysis
2. **Processing**: Status tracking during analysis
3. **Completion**: Results stored with metadata
4. **Retrieval**: Downstream modules access by session_id
5. **Expiry**: Automatic cleanup (Redis) or manual (in-memory)

### Session Data Structure
```python
SessionData:
  - session_id: Unique identifier
  - created_at: Timestamp
  - updated_at: Last modification
  - status: pending|processing|completed|failed
  - analysis_result: Complete TopicAnalysisResult
```

## Configuration

### Environment Variables
- `OPENAI_API_KEY`: OpenAI API key (required)
- `OPENAI_MODEL`: Model name (default: gpt-4)
- `REDIS_HOST`: Redis host (default: localhost)
- `REDIS_PORT`: Redis port (default: 6379)
- `REDIS_DB`: Redis database (default: 0)
- `SESSION_EXPIRY_SECONDS`: Session TTL (default: 86400)

### Configuration Validation
System validates configuration on startup and provides clear error messages.

## Error Handling

### Graceful Degradation
- LLM call failures: Fallback to simpler methods
- JSON parsing errors: Text-based parsing
- Redis unavailable: Automatic in-memory fallback
- Translation errors: Return partial results

### Logging
Services log key operations for debugging and monitoring.

## Extensibility

### Adding New Services
1. Inherit from `LLMBase`
2. Implement service-specific methods
3. Register prompts using `add_prompt_template`
4. Integrate into `TopicUnderstandingService`

### Adding Storage Backends
1. Implement session store interface
2. Add configuration options
3. Update `SessionStore` factory

### Custom LLM Providers
Modify `LLMBase` to support alternative providers (Azure OpenAI, Anthropic, etc.)

## Testing Strategy

### Unit Tests
- Model validation
- Session storage operations
- Service isolation

### Integration Tests
- End-to-end topic analysis
- Storage persistence
- Multi-service coordination

### Example Scripts
- Basic usage demonstrations
- Feature-specific examples
- Error handling scenarios

## Performance Considerations

### LLM Calls
- Sequential for dependent operations
- Parallel where possible (future optimization)
- Caching considerations for repeated topics

### Storage
- In-memory: O(1) access, limited by RAM
- Redis: Network latency, horizontally scalable

### Scaling
- Stateless services enable horizontal scaling
- Redis storage supports distributed deployments
- Consider LLM rate limits and costs

## Future Enhancements

1. **Async Processing**: Background job queue for long-running analyses
2. **Caching**: Cache results for identical topics
3. **Batch Processing**: Analyze multiple topics efficiently
4. **Advanced NLP**: Integrate traditional NLP for validation
5. **Multi-language**: Extend beyond Chinese-English
6. **Quality Metrics**: Automated quality assessment
7. **A/B Testing**: Compare prompt variations
8. **Monitoring**: Metrics and observability
