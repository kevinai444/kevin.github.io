# Quick Start Guide

Get up and running with the research persistence layer in minutes.

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd research-persistence

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

## Basic Usage

### 1. Initialize the Database

```python
import asyncio
from src.database import init_db

async def setup():
    await init_db("sqlite+aiosqlite:///./research.db")

asyncio.run(setup())
```

### 2. Create and Query Data

```python
from src.database import get_session
from src.database.models import Session, Literature
from src.database.repositories import SessionRepository, LiteratureRepository

async def example():
    async for db in get_session():
        # Create a session
        session_repo = SessionRepository(db)
        session = Session(name="My Research", status="active")
        created_session = await session_repo.create(session)
        
        # Add literature
        lit_repo = LiteratureRepository(db)
        paper = Literature(
            title="Important Paper",
            authors="Smith et al.",
            publication_year=2023,
            doi="10.1234/example.2023",
            session_id=created_session.id
        )
        await lit_repo.create(paper)
        
        # Query literature
        all_papers = await lit_repo.search("Important")
        for p in all_papers:
            print(f"Found: {p.title}")

asyncio.run(example())
```

## Database Migrations

```bash
# Generate migration after model changes
alembic revision --autogenerate -m "Add new field"

# Apply migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1

# View migration history
alembic history
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_session_repository.py

# Run in verbose mode
pytest -v
```

## Common Patterns

### Creating Related Entities

```python
# Create a proposal and link it to literature
proposal = Proposal(
    title="Research Proposal",
    session_id=session.id
)
created_proposal = await proposal_repo.create(proposal)

# Create association
from src.database.models import ProposalLiterature
link = ProposalLiterature(
    proposal_id=created_proposal.id,
    literature_id=paper.id,
    relevance_score=0.9
)
db.add(link)
await db.flush()
```

### Searching and Filtering

```python
# Search literature by title
papers = await lit_repo.search_by_title("machine learning")

# Get by year range
recent_papers = await lit_repo.get_by_year_range(2020, 2024)

# Get high-priority proposals
important = await proposal_repo.get_by_priority(min_priority=8)

# Get by DOI
paper = await lit_repo.get_by_doi("10.1234/example.2023")
```

### Updating Records

```python
# Update a session
updated = await session_repo.update(
    session_id,
    {"status": "completed", "description": "Finished research"}
)
```

### Deleting Records

```python
# Delete a proposal
success = await proposal_repo.delete(proposal_id)
```

## Example Application

See `examples/basic_usage.py` for a complete working example that demonstrates:
- Creating a research session
- Adding literature
- Creating proposals with links to literature
- Adding reviews
- Querying across relationships

Run it with:

```bash
PYTHONPATH=/home/engine/project python examples/basic_usage.py
```

## Need Help?

- Check the [README.md](README.md) for comprehensive documentation
- Review test files in `tests/` for usage examples
- Examine the models in `src/database/models/` for available fields

## Project Structure

```
src/database/
├── engine.py           # Database connection management
├── models/             # ORM models
│   ├── session.py     # Research sessions
│   ├── literature.py  # Papers and articles
│   ├── proposal.py    # Research proposals
│   ├── review.py      # Peer reviews
│   ├── reference.py   # Citations
│   └── ...
└── repositories/       # CRUD operations
    ├── session_repository.py
    ├── literature_repository.py
    └── ...
```

## Tips

1. **Always use async/await** - All database operations are asynchronous
2. **Use repositories** - They provide clean, type-safe CRUD operations
3. **Leverage relationships** - Models include relationship definitions for easy navigation
4. **Index your queries** - Frequently queried fields are already indexed
5. **Test your code** - Use the test fixtures in `tests/conftest.py`

Happy coding! 🚀
