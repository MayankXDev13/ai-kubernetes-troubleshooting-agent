from fastapi import APIRouter, Query

from app.models.investigation import DiagnosisResponse
from app.services.investigation_service import run_investigation

router = APIRouter()


@router.post("/investigate", response_model=DiagnosisResponse)
def investigate(context: str | None = Query(default=None)) -> DiagnosisResponse:
    """Run investigation using optional kubeconfig context.

    The UI can pass a selected context name; if omitted the default kubeconfig context is used.
    """
    diagnosis = run_investigation(context=context)
    return DiagnosisResponse(diagnosis=diagnosis)
