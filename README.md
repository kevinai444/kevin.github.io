# Research Persistence Layer

A comprehensive SQLite persistence layer with ORM models for research and literature review systems.

## Features

- **Async SQLAlchemy/SQLModel**: Modern async database operations using SQLModel (SQLAlchemy + Pydantic)
- **Comprehensive Models**: Sessions, Literature, Evaluations, Proposals, Reviews, References
- **Association Tables**: Many-to-many relationships between entities
- **Repository Pattern**: Clean CRUD operations with type safety
- **Database Migrations**: Alembic integration for schema versioning
- **Extensive Tests**: Unit tests for all models and repositories

## Tech Stack

- **ORM**: SQLModel 0.0.14+ (combines SQLAlchemy 2.0 and Pydantic 2.0)
- **Database**: SQLite with aiosqlite for async support
- **Migrations**: Alembic 1.13+
- **Testing**: pytest with pytest-asyncio

## Installation

```bash
pip install -e .
pip install -e ".[dev]"  # For development dependencies
```

## Project Structure

```
src/
├── database/
│   ├── engine.py              # Database engine and session management
│   ├── models/                # ORM models
│   │   ├── base.py           # Base model with common fields
│   │   ├── session.py        # Research session model
│   │   ├── literature.py     # Literature/paper model
│   │   ├── evaluation.py     # Evaluation model
│   │   ├── proposal.py       # Research proposal model
│   │   ├── review.py         # Review model
│   │   ├── reference.py      # Reference/citation model
│   │   └── associations.py   # Association tables
│   ├── repositories/          # Repository classes
│   │   ├── base.py           # Base repository with CRUD
│   │   ├── session_repository.py
│   │   ├── literature_repository.py
│   │   ├── evaluation_repository.py
│   │   ├── proposal_repository.py
│   │   ├── review_repository.py
│   │   └── reference_repository.py
│   └── migrations/            # Alembic migrations
│       ├── env.py
│       └── versions/
tests/                         # Comprehensive test suite
```

## Database Schema

### Core Models

1. **Session**: Research or review sessions
   - Fields: name, description, status, user_id, metadata
   - Relationships: literature, evaluations, proposals

2. **Literature**: Research papers and documents
   - Fields: title, authors, abstract, publication_year, doi, url, keywords, citation_count
   - Relationships: session, references, proposals, reviews
   - Indices: title, publication_year, publication_venue, doi, source

3. **Evaluation**: Quality and relevance assessments
   - Fields: title, evaluation_type, score, criteria, result, evaluator, target_id, target_type
   - Relationships: session
   - Indices: evaluation_type, score, evaluator, target_id, target_type

4. **Proposal**: Research proposals and hypotheses
   - Fields: title, description, content, status, author, category, priority
   - Relationships: session, reviews, literature
   - Indices: status, author, category, priority

5. **Review**: Peer reviews and assessments
   - Fields: title, content, rating, reviewer, status, review_type, recommendations
   - Relationships: proposal, literature
   - Indices: rating, reviewer, status, review_type

6. **Reference**: Citations and bibliographic entries
   - Fields: title, authors, publication_year, doi, isbn, citation_key, bibtex, reference_type
   - Relationships: literature
   - Indices: publication_year, publication_venue, doi, isbn, citation_key, reference_type

### Association Tables

- **LiteratureReference**: Links literature to their references
- **ProposalLiterature**: Links proposals to relevant literature
- **ReviewLiterature**: Links reviews to cited literature

## Usage

### Basic Setup

```python
from src.database import init_db, get_session
from src.database.models import Session, Literature
from src.database.repositories import SessionRepository, LiteratureRepository

# Initialize database
await init_db("sqlite+aiosqlite:///./research.db")

# Get a database session
async for db_session in get_session():
    # Use repositories
    session_repo = SessionRepository(db_session)
    lit_repo = LiteratureRepository(db_session)
    
    # Create a research session
    session = Session(name="My Research", status="active")
    created_session = await session_repo.create(session)
    
    # Add literature
    literature = Literature(
        title="Important Paper",
        authors="Smith et al.",
        publication_year=2023,
        session_id=created_session.id
    )
    await lit_repo.create(literature)
```

### Repository Operations

All repositories inherit from `BaseRepository` providing:

- `create(obj)`: Create a new record
- `get_by_id(id)`: Retrieve by ID
- `get_all(limit, offset)`: List all records
- `update(id, data)`: Update a record
- `delete(id)`: Delete a record
- `count()`: Count total records

Plus specialized query methods per repository (e.g., `search_by_title`, `get_by_status`).

### Database Migrations

```bash
# Generate a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_session_repository.py

# Run specific test
pytest tests/test_session_repository.py::TestSessionRepository::test_create_session
```

## Development

### Memory Commands

Key development commands to remember:

```bash
# Generate database migration
alembic revision --autogenerate -m "migration message"

# Apply migrations
alembic upgrade head

# Run tests
pytest

# Run tests with coverage
pytest --cov=src
```

## Design Decisions

1. **SQLModel over pure SQLAlchemy**: Combines type safety of Pydantic with ORM capabilities
2. **Async by default**: All database operations use async/await for better performance
3. **Repository pattern**: Encapsulates data access logic, making it easy to test and maintain
4. **Comprehensive indexing**: All frequently queried fields have indices
5. **Flexible associations**: Many-to-many relationships with additional metadata
6. **Metadata fields**: JSON-serializable metadata field on all models for extensibility
7. **Soft schema**: Optional fields allow gradual data enrichment
8. **Timestamps**: All models include created_at and updated_at for auditing

## License

MIT
