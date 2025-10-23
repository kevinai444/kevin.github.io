# Topic Understanding and Preprocessing Module

A comprehensive service for analyzing Chinese research topics using LLM-powered concept extraction, keyword analysis, bilingual translation, and query generation.

## Features

- **Topic Analysis**: Analyze Chinese research topics using LLM for concept extraction and research direction breakdown
- **Keyword Extraction**: Extract 3-5 core terms from research topics
- **Bilingual Translation**: High-quality Chinese-English translation pipeline
- **Query Generation**: Generate diversified search query variants with synonyms and related terms
- **Session Storage**: Store intermediate results linked to sessions for downstream modules

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

3. Run the service:
```bash
python -m src.main
```

## Quick Start

### Command Line Interface

Analyze a topic:
```bash
python cli.py analyze "深度学习在医学图像分析中的应用"
```

Extract keywords only:
```bash
python cli.py keywords "深度学习在医学图像分析中的应用"
```

Translate text:
```bash
python cli.py translate "深度学习" --alternatives 3
```

Generate search queries:
```bash
python cli.py queries "深度学习在医学图像分析中的应用" --num 10
```

Manage sessions:
```bash
python cli.py session list
python cli.py session get --session-id <session-id>
```

### Using Makefile

```bash
make setup      # Initial setup
make install    # Install dependencies
make test       # Run tests
make run        # Run main service
make example    # Run examples
```

## Project Structure

```
src/
├── models/          # Data models
├── services/        # Core services
├── storage/         # Session storage
├── config.py        # Configuration
└── main.py          # Main entry point
```

## Usage Example

```python
from src.services.topic_service import TopicUnderstandingService
from src.storage.session_store import SessionStore

service = TopicUnderstandingService()
session_store = SessionStore()

# Analyze topic
topic = "深度学习在医学图像分析中的应用"
session_id = "unique_session_id"

result = service.analyze_topic(topic, session_id)

# Retrieve results from session
stored_result = session_store.get_session_data(session_id)
```

## Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Quick start guide with examples
- **[API.md](API.md)** - Complete API documentation
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design
- **[CHANGELOG.md](CHANGELOG.md)** - Version history and changes

## Key Features in Detail

### 1. LLM-Powered Analysis
Uses OpenAI GPT-4 (configurable) to understand research topics in Chinese, extracting nuanced concepts and academic terminology.

### 2. Bilingual Support
Generates high-quality translations with quality scoring, enabling cross-language research and database queries.

### 3. Query Diversification
Creates 10+ search query variants including:
- Synonym variations
- Query expansions with related terms
- Both Chinese and English versions
- Different query types (keyword, expansion, related)

### 4. Session Management
Stores all intermediate results linked to session IDs for:
- Downstream module access
- Resume capability
- Result caching
- Audit trails

### 5. Prompt Template Documentation
Tracks all LLM prompts used during analysis for:
- Reproducibility
- Auditing
- Prompt optimization
- Quality assurance

## Docker Deployment

Build and run with Docker:

```bash
docker-compose up
```

Or build manually:

```bash
docker build -t topic-service .
docker run -e OPENAI_API_KEY=your-key topic-service
```

## Testing

Run tests:
```bash
make test
# or
python -m unittest discover tests -v
```

## Contributing

Contributions are welcome! Please ensure:
- Code follows existing style
- Tests are included
- Documentation is updated

## License

MIT License - see [LICENSE](LICENSE) file for details.
