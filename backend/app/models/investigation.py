from typing import Any

from pydantic import BaseModel, Field


class KubectlCommandResult(BaseModel):
    command: list[str]
    returncode: int
    stdout: str = ""
    stderr: str = ""
    success: bool = False


class KubectlError(BaseModel):
    command: list[str]
    returncode: int
    stderr: str


class PodProblem(BaseModel):
    name: str
    namespace: str
    status: str
    reason: str | None = None


class PodInspectionResult(BaseModel):
    healthy: bool
    problematic_pods: list[PodProblem] = Field(default_factory=list)
    summary: str = ""
    raw_output: Any | None = None


class LogFinding(BaseModel):
    name: str
    namespace: str
    container: str | None = None
    lines: list[str] = Field(default_factory=list)
    source: str = ""


class LogsCollectionResult(BaseModel):
    findings: list[LogFinding] = Field(default_factory=list)
    inspected_pods: list[str] = Field(default_factory=list)


class EventFinding(BaseModel):
    type: str
    reason: str
    message: str
    namespace: str | None = None
    involved_object: str | None = None


class EventsAnalysisResult(BaseModel):
    findings: list[EventFinding] = Field(default_factory=list)
    raw_output: Any | None = None


class DeploymentFinding(BaseModel):
    name: str
    namespace: str
    available_replicas: int = 0
    unavailable_replicas: int = 0
    ready_replicas: int = 0
    conditions: list[str] = Field(default_factory=list)
    healthy: bool = True
    details: str = ""


class DeploymentInspectionResult(BaseModel):
    healthy: bool
    findings: list[DeploymentFinding] = Field(default_factory=list)
    raw_output: Any | None = None


class NetworkFinding(BaseModel):
    service: str
    namespace: str
    issue: str
    details: str = ""


class NetworkInspectionResult(BaseModel):
    healthy: bool
    findings: list[NetworkFinding] = Field(default_factory=list)
    raw_output: Any | None = None


class InvestigationResult(BaseModel):
    pods: PodInspectionResult
    logs: LogsCollectionResult
    events: EventsAnalysisResult
    deployments: DeploymentInspectionResult
    network: NetworkInspectionResult


class InvestigationResponse(BaseModel):
    status: str = "success"
    investigation: InvestigationResult


class DiagnosisResult(BaseModel):
    root_cause: str
    explanation: str
    fix: str
    kubectl_command: str
    prevention_recommendation: str = ""
    confidence: int = Field(ge=0, le=100)


class DiagnosisResponse(BaseModel):
    status: str = "success"
    diagnosis: DiagnosisResult
