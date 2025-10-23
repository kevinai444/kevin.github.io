# API Documentation

## Base URL
```
http://localhost:8000
```

## Endpoints

### Health & Info

#### GET /
Get application information

**Response:**
```json
{
  "app": "FastAPI Backend",
  "version": "1.0.0",
  "status": "running"
}
```

#### GET /health
Health check endpoint

**Response:**
```json
{
  "status": "healthy"
}
```

---

### Analysis API

#### POST /api/analyze
Submit data for analysis

**Request Body:**
```json
{
  "data": {
    "key": "value"
  },
  "options": {
    "option1": "value1"
  }
}
```

**Response (202 Accepted):**
```json
{
  "session_id": "abc123",
  "status": "processing",
  "message": "Analysis started successfully"
}
```

---

### Status API

#### GET /api/status/{session_id}
Get the status of an analysis session

**Path Parameters:**
- `session_id` (string): The session identifier

**Response (200 OK):**
```json
{
  "session_id": "abc123",
  "status": "completed",
  "progress": 100.0,
  "result": {
    "key": "value"
  },
  "error": null
}
```

**Status Values:**
- `pending`: Session created, not yet started
- `processing`: Analysis in progress
- `completed`: Analysis completed successfully
- `failed`: Analysis failed with error

**Error Response (404 Not Found):**
```json
{
  "detail": "Session abc123 not found"
}
```

---

### Export API

#### POST /api/export/{session_id}
Export the results of a completed analysis

**Path Parameters:**
- `session_id` (string): The session identifier

**Request Body:**
```json
{
  "format": "json",
  "options": {
    "include_metadata": true
  }
}
```

**Supported Formats:**
- `json`: JSON format
- `csv`: CSV format

**Response (200 OK):**
```json
{
  "session_id": "abc123",
  "download_url": "/downloads/abc123.json",
  "data": {
    "format": "json",
    "data": {...}
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Cannot export session with status: processing"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Session abc123 not found"
}
```

---

### WebSocket API

#### WS /ws/progress/{session_id}
Real-time progress updates for an analysis session

**Path Parameters:**
- `session_id` (string): The session identifier

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/progress/abc123');

ws.onopen = () => {
  console.log('Connected');
  ws.send('ping');
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Progress:', data);
};
```

**Messages Received:**
```json
{
  "session_id": "abc123",
  "progress": 50.0,
  "status": "processing",
  "message": "Processing data..."
}
```

**Connection Status:**
```json
{
  "session_id": "abc123",
  "status": "connected",
  "message": "WebSocket connection active"
}
```

---

## Error Handling

All endpoints use standard HTTP status codes and return error responses in the following format:

**Client Errors (4xx):**
```json
{
  "error": "Bad Request",
  "detail": "Invalid input data"
}
```

**Server Errors (5xx):**
```json
{
  "error": "Internal Server Error",
  "detail": "An unexpected error occurred. Please try again later."
}
```

---

## Interactive Documentation

Once the application is running, you can access interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide a complete reference with the ability to test endpoints directly in the browser.
