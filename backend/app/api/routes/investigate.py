from fastapi import APIRouter

from app.models.investigation import DiagnosisResponse
from app.services.investigation_service import run_investigation

router = APIRouter()


@router.post("/investigate", response_model=DiagnosisResponse)
def investigate() -> DiagnosisResponse:
    diagnosis = run_investigation()
    return DiagnosisResponse(diagnosis=diagnosis)
