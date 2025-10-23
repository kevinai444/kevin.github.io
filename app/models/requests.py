from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    data: Dict[str, Any] = Field(..., description="Data to analyze")
    options: Optional[Dict[str, Any]] = Field(default=None, description="Analysis options")
    
    class Config:
        json_schema_extra = {
            "example": {
                "data": {"key": "value"},
                "options": {"option1": "value1"}
            }
        }


class ExportRequest(BaseModel):
    format: str = Field(default="json", description="Export format (json, csv, etc.)")
    options: Optional[Dict[str, Any]] = Field(default=None, description="Export options")
    
    class Config:
        json_schema_extra = {
            "example": {
                "format": "json",
                "options": {"include_metadata": True}
            }
        }
