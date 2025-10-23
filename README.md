# FastAPI Backend Application

A modular FastAPI backend application with analysis, status tracking, and export capabilities.

## Features

- **Modular Architecture**: Organized into api, services, models, and core packages
- **Async Settings**: Configuration management using Pydantic BaseSettings
- **Logging**: Structured logging configuration
- **Error Handling**: Custom middleware for global error handling
- **CORS Support**: Configured for frontend access
- **WebSocket Support**: Real-time progress updates
- **RESTful API**: Clean API endpoints for analysis, status, and export

## Project Structure

```
app/
├── api/
│   └── routes/
│       ├── analyze.py      # POST /api/analyze
│       ├── status.py       # GET /api/status/{session_id}
│       ├── export.py       # POST /api/export/{session_id}
│       └── websocket.py    # WS /ws/progress/{session_id}
├── services/
│   ├── analysis_service.py
│   └── export_service.py
├── models/
│   ├── requests.py
│   └── responses.py
├── core/
│   ├── config.py           # Settings management
│   ├── logging_config.py   # Logging setup
│   └── middleware.py       # Error handling middleware
└── main.py                 # Application entrypoint
```

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

## Running the Application

Development mode:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Production mode:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

### REST Endpoints

- **POST /api/analyze**: Submit data for analysis
  - Returns a session ID for tracking
  
- **GET /api/status/{session_id}**: Get analysis status
  - Returns current status, progress, and results
  
- **POST /api/export/{session_id}**: Export analysis results
  - Supports multiple export formats (json, csv, etc.)

### WebSocket

- **WS /ws/progress/{session_id}**: Real-time progress updates
  - Receive live progress updates during analysis

### Health Checks

- **GET /**: Application info
- **GET /health**: Health check endpoint

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Configuration

Configuration is managed through environment variables. See `.env.example` for available options:

- `APP_NAME`: Application name
- `APP_VERSION`: Application version
- `DEBUG`: Debug mode (True/False)
- `API_PREFIX`: API route prefix (default: /api)
- `CORS_ORIGINS`: Allowed CORS origins
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)

## Development

The application uses:
- **FastAPI**: Modern, fast web framework
- **Pydantic**: Data validation using Python type annotations
- **Uvicorn**: Lightning-fast ASGI server
- **WebSockets**: Real-time bidirectional communication

## Lifespan Events

The application implements lifespan events for:
- Startup initialization
- Resource cleanup on shutdown
- Logging of application lifecycle events
