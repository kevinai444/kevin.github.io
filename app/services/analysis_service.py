import logging
import uuid
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class AnalysisService:
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}
    
    async def create_session(self, data: Dict[str, Any], options: Optional[Dict[str, Any]] = None) -> str:
        session_id = str(uuid.uuid4())
        
        self.sessions[session_id] = {
            "id": session_id,
            "status": "pending",
            "progress": 0.0,
            "data": data,
            "options": options or {},
            "result": None,
            "error": None,
        }
        
        logger.info(f"Created analysis session: {session_id}")
        return session_id
    
    async def get_status(self, session_id: str) -> Optional[Dict[str, Any]]:
        session = self.sessions.get(session_id)
        if not session:
            return None
        
        return {
            "session_id": session_id,
            "status": session["status"],
            "progress": session["progress"],
            "result": session["result"],
            "error": session["error"],
        }
    
    async def start_analysis(self, session_id: str) -> None:
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
        
        self.sessions[session_id]["status"] = "processing"
        logger.info(f"Started analysis for session: {session_id}")
    
    async def update_progress(self, session_id: str, progress: float, status: str) -> None:
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
        
        self.sessions[session_id]["progress"] = progress
        self.sessions[session_id]["status"] = status
        logger.debug(f"Updated session {session_id}: {status} ({progress}%)")
    
    async def complete_analysis(self, session_id: str, result: Dict[str, Any]) -> None:
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
        
        self.sessions[session_id]["status"] = "completed"
        self.sessions[session_id]["progress"] = 100.0
        self.sessions[session_id]["result"] = result
        logger.info(f"Completed analysis for session: {session_id}")
    
    async def fail_analysis(self, session_id: str, error: str) -> None:
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
        
        self.sessions[session_id]["status"] = "failed"
        self.sessions[session_id]["error"] = error
        logger.error(f"Analysis failed for session {session_id}: {error}")
