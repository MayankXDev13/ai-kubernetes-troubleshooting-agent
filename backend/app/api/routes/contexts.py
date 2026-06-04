from fastapi import APIRouter
from app.kubernetes.kubectl_executor import KubectlExecutor

router = APIRouter()

@router.get("/contexts", response_model=list[str])
def list_contexts() -> list[str]:
    """Return available kubeconfig contexts for selection in the UI."""
    executor = KubectlExecutor()
    return executor.list_contexts()
