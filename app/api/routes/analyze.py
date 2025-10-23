import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.models.requests import AnalyzeRequest
from app.models.responses import AnalyzeResponse
from app.services.analysis_service import AnalysisService

logger = logging.getLogger(__name__)

router = APIRouter()


def get_analysis_service() -> AnalysisService:
    return AnalysisService()


@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Start analysis",
    description="Submit data for analysis and receive a session ID for tracking progress",
)
async def analyze(
    request: AnalyzeRequest,
    service: AnalysisService = Depends(get_analysis_service),
):
    try:
        session_id = await service.create_session(request.data, request.options)
        await service.start_analysis(session_id)
        
        return AnalyzeResponse(
            session_id=session_id,
            status="processing",
            message="Analysis started successfully",
        )
    except Exception as e:
        logger.error(f"Error starting analysis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start analysis: {str(e)}",
        )
