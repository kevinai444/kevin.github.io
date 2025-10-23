import logging

from fastapi import APIRouter, Depends, HTTPException, Path, status

from app.models.requests import ExportRequest
from app.models.responses import ExportResponse
from app.services.analysis_service import AnalysisService
from app.services.export_service import ExportService

logger = logging.getLogger(__name__)

router = APIRouter()


def get_analysis_service() -> AnalysisService:
    return AnalysisService()


def get_export_service() -> ExportService:
    return ExportService()


@router.post(
    "/export/{session_id}",
    response_model=ExportResponse,
    status_code=status.HTTP_200_OK,
    summary="Export analysis results",
    description="Export the results of a completed analysis session in the specified format",
)
async def export_session(
    session_id: str = Path(..., description="The session ID to export"),
    request: ExportRequest = ExportRequest(),
    analysis_service: AnalysisService = Depends(get_analysis_service),
    export_service: ExportService = Depends(get_export_service),
):
    session_status = await analysis_service.get_status(session_id)
    
    if not session_status:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session {session_id} not found",
        )
    
    if session_status["status"] != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot export session with status: {session_status['status']}",
        )
    
    try:
        export_data = await export_service.export_session(
            session_status,
            export_format=request.format,
            options=request.options,
        )
        
        return ExportResponse(
            session_id=session_id,
            data=export_data,
        )
    except Exception as e:
        logger.error(f"Error exporting session {session_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export session: {str(e)}",
        )
