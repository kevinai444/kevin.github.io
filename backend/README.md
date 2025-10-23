# Backend - FastAPI

FastAPI backend application for the full-stack project.

## Setup

### Virtual Environment

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Install Dependencies

Production dependencies:
```bash
pip install -r requirements.txt
```

Development dependencies:
```bash
pip install -r requirements-dev.txt
```

## Running the Application

### Development Server

```bash
# Using npm scripts
npm run dev

# Using make
make dev

# Direct command
uvicorn app.main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Production Server

```bash
npm run start
```

## Development

### Code Quality

Run linting:
```bash
npm run lint
# or
make lint
```

Format code:
```bash
npm run format
# or
make format
```

Type checking:
```bash
npm run type-check
# or
make type-check
```

### Testing

Run tests:
```bash
npm test
# or
make test
# or
pytest
```

Run tests with coverage:
```bash
npm run test:cov
```

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   └── main.py         # FastAPI application entry point
├── tests/
│   ├── __init__.py
│   └── test_main.py    # Test files
├── requirements.txt     # Production dependencies
├── requirements-dev.txt # Development dependencies
├── pyproject.toml      # Python project configuration
├── package.json        # NPM scripts for convenience
├── Makefile           # Make commands
└── README.md          # This file
```

## API Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check endpoint
- `GET /docs` - OpenAPI documentation (Swagger UI)
- `GET /redoc` - OpenAPI documentation (ReDoc)
