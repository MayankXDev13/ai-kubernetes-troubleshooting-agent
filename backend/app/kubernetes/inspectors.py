from __future__ import annotations

import json
from dataclasses import dataclass, field

from app.kubernetes.kubectl_executor import KubectlExecutor
from app.models.investigation import (
    DeploymentFinding,
    DeploymentInspectionResult,
    EventFinding,
    EventsAnalysisResult,
    InvestigationResult,
    LogFinding,
    LogsCollectionResult,
    NetworkFinding,
    NetworkInspectionResult,
    PodInspectionResult,
    PodProblem,
)


UNHEALTHY_POD_PATTERNS = {
    "CrashLoopBackOff",
    "ImagePullBackOff",
    "Pending",
    "Error",
    "OOMKilled",
    "ContainerCreating",
}

EVENT_PATTERNS = {
    "FailedScheduling",
    "BackOff",
    "FailedMount",
    "FailedPull",
    "ErrImagePull",
    "Unhealthy",
}

LOG_PATTERNS = (
    "exception",
    "error",
    "failed",
    "connection refused",
    "missing",
    "env",
    "startup",
    "panic",
)


@dataclass(slots=True)
class PodInspector:
    executor: KubectlExecutor

    def inspect(self) -> PodInspectionResult:
        result = self.executor.run(["get", "pods", "-A", "-o", "json"])
        if not result["success"]:
            return PodInspectionResult(healthy=False, summary="Failed to list pods", raw_output=result)

        data = json.loads(result["stdout"] or "{}")
        problematic: list[PodProblem] = []

        for item in data.get("items", []):
            metadata = item.get("metadata", {})
            status = item.get("status", {})
            namespace = metadata.get("namespace", "default")
            name = metadata.get("name", "unknown")
            phase = status.get("phase", "Unknown")
            reason = status.get("reason") or phase

            container_statuses = status.get("containerStatuses", []) or []
            if phase in {"Pending", "Failed", "Unknown"}:
                problematic.append(PodProblem(name=name, namespace=namespace, status=phase, reason=reason))
                continue

            for container_status in container_statuses:
                waiting = container_status.get("state", {}).get("waiting", {})
                terminated = container_status.get("state", {}).get("terminated", {})
                container_reason = waiting.get("reason") or terminated.get("reason")
                if container_reason in UNHEALTHY_POD_PATTERNS:
                    problematic.append(
                        PodProblem(
                            name=name,
                            namespace=namespace,
                            status=container_reason,
                            reason=container_reason,
                        )
                    )
                    break

        return PodInspectionResult(
            healthy=len(problematic) == 0,
            problematic_pods=problematic,
            summary=f"Found {len(problematic)} problematic pods" if problematic else "All checked pods look healthy",
            raw_output=data,
        )


@dataclass(slots=True)
class LogsCollector:
    executor: KubectlExecutor
    max_lines: int = 60
    max_pods: int = 10

    def collect(self, pod_result: PodInspectionResult) -> LogsCollectionResult:
        findings: list[LogFinding] = []
        inspected_pods: list[str] = []

        for pod in pod_result.problematic_pods[: self.max_pods]:
            inspected_pods.append(f"{pod.namespace}/{pod.name}")
            result = self.executor.run(["logs", pod.name, "-n", pod.namespace, "--tail", str(self.max_lines)])
            if not result["success"]:
                findings.append(
                    LogFinding(
                        name=pod.name,
                        namespace=pod.namespace,
                        lines=[str(result["stderr"] or "failed to read logs")],
                        source="kubectl logs failed",
                    )
                )
                continue

            matching_lines: list[str] = []
            for line in (result["stdout"] or "").splitlines():
                lower_line = line.lower()
                if any(pattern in lower_line for pattern in LOG_PATTERNS):
                    matching_lines.append(line)
                if len(matching_lines) >= self.max_lines:
                    break

            if matching_lines:
                findings.append(
                    LogFinding(
                        name=pod.name,
                        namespace=pod.namespace,
                        lines=matching_lines,
                        source="filtered logs",
                    )
                )

        return LogsCollectionResult(findings=findings, inspected_pods=inspected_pods)


@dataclass(slots=True)
class EventsAnalyzer:
    executor: KubectlExecutor

    def analyze(self) -> EventsAnalysisResult:
        result = self.executor.run(["get", "events", "-A", "-o", "json"])
        if not result["success"]:
            return EventsAnalysisResult(findings=[], raw_output=result)

        data = json.loads(result["stdout"] or "{}")
        findings: list[EventFinding] = []

        for item in data.get("items", []):
            reason = item.get("reason", "")
            message = item.get("message", "")
            if reason not in EVENT_PATTERNS and not any(pattern.lower() in message.lower() for pattern in EVENT_PATTERNS):
                continue
            involved = item.get("involvedObject", {})
            findings.append(
                EventFinding(
                    type=item.get("type", "Unknown"),
                    reason=reason,
                    message=message,
                    namespace=item.get("metadata", {}).get("namespace"),
                    involved_object=f"{involved.get('kind', '')}/{involved.get('name', '')}".strip("/"),
                )
            )

        return EventsAnalysisResult(findings=findings, raw_output=data)


@dataclass(slots=True)
class DeploymentInspector:
    executor: KubectlExecutor

    def inspect(self) -> DeploymentInspectionResult:
        result = self.executor.run(["get", "deployments", "-A", "-o", "json"])
        if not result["success"]:
            return DeploymentInspectionResult(healthy=False, findings=[], raw_output=result)

        data = json.loads(result["stdout"] or "{}")
        findings: list[DeploymentFinding] = []

        for item in data.get("items", []):
            metadata = item.get("metadata", {})
            status = item.get("status", {})
            conditions = [condition.get("reason", condition.get("type", "")) for condition in status.get("conditions", []) or []]
            available = status.get("availableReplicas", 0) or 0
            unavailable = status.get("unavailableReplicas", 0) or 0
            ready = status.get("readyReplicas", 0) or 0
            desired = status.get("replicas", 0) or 0
            healthy = unavailable == 0 and ready >= desired
            if not healthy:
                findings.append(
                    DeploymentFinding(
                        name=metadata.get("name", "unknown"),
                        namespace=metadata.get("namespace", "default"),
                        available_replicas=available,
                        unavailable_replicas=unavailable,
                        ready_replicas=ready,
                        conditions=conditions,
                        healthy=False,
                        details="Deployment has unavailable or unready replicas",
                    )
                )

        return DeploymentInspectionResult(healthy=len(findings) == 0, findings=findings, raw_output=data)


@dataclass(slots=True)
class NetworkInspector:
    executor: KubectlExecutor

    def inspect(self) -> NetworkInspectionResult:
        services = self.executor.run(["get", "svc", "-A", "-o", "json"])
        endpoints = self.executor.run(["get", "endpoints", "-A", "-o", "json"])
        if not services["success"]:
            return NetworkInspectionResult(healthy=False, findings=[], raw_output={"services": services, "endpoints": endpoints})

        service_data = json.loads(services["stdout"] or "{}")
        endpoint_data = json.loads(endpoints["stdout"] or "{}") if endpoints["success"] else {"items": []}

        endpoint_lookup = {
            (item.get("metadata", {}).get("namespace", "default"), item.get("metadata", {}).get("name", "")): item
            for item in endpoint_data.get("items", [])
        }

        findings: list[NetworkFinding] = []
        for item in service_data.get("items", []):
            metadata = item.get("metadata", {})
            spec = item.get("spec", {})
            namespace = metadata.get("namespace", "default")
            name = metadata.get("name", "unknown")
            selector = spec.get("selector") or {}
            if not selector:
                findings.append(NetworkFinding(service=name, namespace=namespace, issue="Selector mismatch", details="Service has no selector"))
                continue
            endpoint_item = endpoint_lookup.get((namespace, name))
            subsets = (endpoint_item or {}).get("subsets", [])
            if not subsets:
                findings.append(NetworkFinding(service=name, namespace=namespace, issue="Missing endpoints", details="Service has no ready endpoints"))

        return NetworkInspectionResult(healthy=len(findings) == 0, findings=findings, raw_output={"services": service_data, "endpoints": endpoint_data})


@dataclass(slots=True)
class InvestigationService:
    executor: KubectlExecutor = field(default_factory=KubectlExecutor)

    def run(self) -> InvestigationResult:
        pod_result = PodInspector(self.executor).inspect()
        logs_result = LogsCollector(self.executor).collect(pod_result)
        events_result = EventsAnalyzer(self.executor).analyze()
        deployment_result = DeploymentInspector(self.executor).inspect()
        network_result = NetworkInspector(self.executor).inspect()

        return InvestigationResult(
            pods=pod_result,
            logs=logs_result,
            events=events_result,
            deployments=deployment_result,
            network=network_result,
        )
