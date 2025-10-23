import json
from typing import Optional, Dict, Any, List
from datetime import datetime
from src.models.topic_models import SessionData, TopicAnalysisResult


class InMemorySessionStore:
    def __init__(self):
        self.sessions: Dict[str, SessionData] = {}
    
    def save(self, session_id: str, data: SessionData) -> bool:
        self.sessions[session_id] = data
        return True
    
    def get(self, session_id: str) -> Optional[SessionData]:
        return self.sessions.get(session_id)
    
    def delete(self, session_id: str) -> bool:
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False
    
    def list_all(self) -> List[str]:
        return list(self.sessions.keys())
    
    def clear(self) -> bool:
        self.sessions.clear()
        return True


class SessionStore:
    def __init__(self, use_redis: bool = False):
        self.use_redis = use_redis
        
        if use_redis:
            try:
                from src.storage.redis_store import RedisSessionStore
                self.store = RedisSessionStore()
            except (ImportError, Exception) as e:
                print(f"[SessionStore] Redis not available, falling back to in-memory storage: {e}")
                self.store = InMemorySessionStore()
        else:
            self.store = InMemorySessionStore()
    
    def save_analysis_result(self, session_id: str, result: TopicAnalysisResult) -> bool:
        session_data = self.get_session_data(session_id)
        
        if session_data is None:
            session_data = SessionData(
                session_id=session_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                analysis_result=result,
                status="completed"
            )
        else:
            session_data.analysis_result = result
            session_data.updated_at = datetime.utcnow()
            session_data.status = "completed"
        
        return self.store.save(session_id, session_data)
    
    def get_session_data(self, session_id: str) -> Optional[SessionData]:
        return self.store.get(session_id)
    
    def get_analysis_result(self, session_id: str) -> Optional[TopicAnalysisResult]:
        session_data = self.get_session_data(session_id)
        if session_data:
            return session_data.analysis_result
        return None
    
    def update_session_status(self, session_id: str, status: str) -> bool:
        session_data = self.get_session_data(session_id)
        
        if session_data is None:
            session_data = SessionData(
                session_id=session_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                status=status
            )
        else:
            session_data.status = status
            session_data.updated_at = datetime.utcnow()
        
        return self.store.save(session_id, session_data)
    
    def delete_session(self, session_id: str) -> bool:
        return self.store.delete(session_id)
    
    def list_sessions(self) -> List[str]:
        return self.store.list_all()
    
    def clear_all_sessions(self) -> bool:
        return self.store.clear()
