import logging

from fastapi import APIRouter, Depends, HTTPException, Path, status

from app.models.responses import StatusResponse
from app.services.analysis_service import AnalysisService

logger = logging.getLogger(__name__)

router = APIRouter()


def get_analysis_service() -> AnalysisService:
    return AnalysisService()


@router.get(
    "/status/{session_id}",
    response_model=StatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Get analysis status",
    description="Retrieve the current status and progress of an analysis session",
)
async def get_status(
    session_id: str = Path(..., description="The session ID to check"),
    service: AnalysisService = Depends(get_analysis_service),
):
    session_status = await service.get_status(session_id)
    
    if not session_status:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found",
        )
    
    return StatusResponse(**session_status)
