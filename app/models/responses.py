from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class AnalyzeResponse(BaseModel):
    session_id: str = Field(..., description="Unique session identifier")
    status: str = Field(..., description="Analysis status")
    message: str = Field(..., description="Status message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "abc123",
                "status": "processing",
                "message": "Analysis started successfully"
            }
        }


class StatusResponse(BaseModel):
    session_id: str = Field(..., description="Session identifier")
    status: str = Field(..., description="Current status")
    progress: float = Field(..., description="Progress percentage (0-100)")
    result: Optional[Dict[str, Any]] = Field(default=None, description="Analysis result if completed")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "abc123",
                "status": "completed",
                "progress": 100.0,
                "result": {"key": "value"}
            }
        }


class ExportResponse(BaseModel):
    session_id: str = Field(..., description="Session identifier")
    download_url: Optional[str] = Field(default=None, description="Download URL for exported data")
    data: Optional[Any] = Field(default=None, description="Exported data if inline")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "abc123",
                "download_url": "/downloads/abc123.json"
            }
        }


class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error type")
    detail: str = Field(..., description="Error details")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "Bad Request",
                "detail": "Invalid input data"
            }
        }


class ProgressMessage(BaseModel):
    session_id: str = Field(..., description="Session identifier")
    progress: float = Field(..., description="Progress percentage (0-100)")
    status: str = Field(..., description="Current status")
    message: Optional[str] = Field(default=None, description="Progress message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "abc123",
                "progress": 50.0,
                "status": "processing",
                "message": "Processing data..."
            }
        }
