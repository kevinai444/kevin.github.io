# Full-Stack Application

A full-stack application with FastAPI backend and React/Vite frontend.

## Project Structure

```
.
├── backend/          # FastAPI backend application
├── frontend/         # React/Vite frontend application
├── shared/           # Shared assets and resources
│   └── assets/       # Images, fonts, etc.
├── .editorconfig     # Editor configuration
├── .gitignore        # Git ignore rules
└── README.md         # This file
```

## Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher
- npm or yarn

## Getting Started

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

5. Run the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run the development server:
   ```bash
   npm run dev
   ```

The application will be available at `http://localhost:5173`

## Development

### Running Both Services

You can run both the backend and frontend simultaneously using separate terminal windows or tabs.

### Code Quality

This project uses automated code formatting and linting:

#### Backend (Python)
- **Ruff**: Fast Python linter and formatter
- **isort**: Import sorting
- **Black**: Code formatting

Run checks:
```bash
cd backend
npm run lint      # or make lint
npm run format    # or make format
```

#### Frontend (JavaScript/TypeScript)
- **ESLint**: Linting
- **Prettier**: Code formatting

Run checks:
```bash
cd frontend
npm run lint
npm run format
```

### Pre-commit Hooks

This project uses pre-commit hooks to ensure code quality. To set up:

```bash
pip install pre-commit
pre-commit install
```

Hooks will run automatically on git commit. To run manually:
```bash
pre-commit run --all-files
```

## Building for Production

### Backend

The backend doesn't require a build step. Deploy using a production ASGI server like Gunicorn with Uvicorn workers:

```bash
cd backend
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend

Build the frontend for production:

```bash
cd frontend
npm run build
```

The optimized files will be in the `frontend/dist` directory.

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## License

TBD

## Contributing

TBD
