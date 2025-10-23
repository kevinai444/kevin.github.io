import asyncio
import logging
from typing import Dict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.models.responses import ProgressMessage

logger = logging.getLogger(__name__)

router = APIRouter()


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info(f"WebSocket connected for session: {session_id}")
    
    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]
            logger.info(f"WebSocket disconnected for session: {session_id}")
    
    async def send_progress(self, session_id: str, message: ProgressMessage):
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_json(message.model_dump())
            except Exception as e:
                logger.error(f"Error sending progress to {session_id}: {str(e)}")
                self.disconnect(session_id)


manager = ConnectionManager()


@router.websocket("/ws/progress/{session_id}")
async def websocket_progress(websocket: WebSocket, session_id: str):
    await manager.connect(websocket, session_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            logger.debug(f"Received from {session_id}: {data}")
            
            await websocket.send_json({
                "session_id": session_id,
                "status": "connected",
                "message": "WebSocket connection active",
            })
    except WebSocketDisconnect:
        manager.disconnect(session_id)
        logger.info(f"WebSocket disconnected for session: {session_id}")
    except Exception as e:
        logger.error(f"WebSocket error for session {session_id}: {str(e)}")
        manager.disconnect(session_id)
