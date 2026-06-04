from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import httpx
from loguru import logger

from app.core.config import settings
from app.models.investigation import DiagnosisResult, InvestigationResult


SYSTEM_PROMPT = """You are a Senior Kubernetes SRE.
You analyze Kubernetes investigation evidence and return only valid JSON.

You must be precise, practical, and deterministic.
Do not give generic advice.
Correlate pod status, logs, events, deployment health, and networking findings.

Return JSON with exactly these keys:
- root_cause
- explanation
- fix
- kubectl_command
- prevention_recommendation
- confidence

Rules:
- confidence must be an integer from 0 to 100
- kubectl_command must be a single practical kubectl command
- root_cause should be concise
- explanation should connect evidence to the cause
- fix should be actionable and Kubernetes-specific
- prevention_recommendation should reduce recurrence
"""


@dataclass(slots=True)
class OpenRouterClient:
    api_key: str
    model: str
    base_url: str = settings.openrouter_base_url
    timeout_seconds: float = 30.0
    max_retries: int = 2

    def complete(self, messages: list[dict[str, str]]) -> str:
        if not self.api_key:
            raise RuntimeError("OPENROUTER_API_KEY is not configured")
        if not self.model:
            raise RuntimeError("OPENROUTER_MODEL is not configured")

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.2,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",
            "X-Title": "ai-kubernetes-agent",
        }

        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    response = client.post(f"{self.base_url}/chat/completions", json=payload, headers=headers)
                    response.raise_for_status()
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
            except (httpx.TimeoutException, httpx.HTTPError, KeyError, IndexError, ValueError) as exc:
                last_error = exc
                logger.error("OpenRouter request failed on attempt {}: {}", attempt + 1, exc)

        raise RuntimeError("OpenRouter request failed") from last_error


def build_prompt(investigation: InvestigationResult) -> str:
    payload = {
        "pod_status": investigation.pods.model_dump(),
        "logs": investigation.logs.model_dump(),
        "events": investigation.events.model_dump(),
        "deployment_health": investigation.deployments.model_dump(),
        "networking_findings": investigation.network.model_dump(),
    }
    return (
        "Kubernetes investigation evidence:\n"
        f"{json.dumps(payload, indent=2, default=str)}\n\n"
        "Analyze the evidence and return the diagnosis as strict JSON only."
    )


def local_fallback_diagnosis(investigation: InvestigationResult) -> DiagnosisResult:
    pod = investigation.pods.problematic_pods[0] if investigation.pods.problematic_pods else None
    log_lines: list[str] = []
    if investigation.logs.findings:
        log_lines = investigation.logs.findings[0].lines

    if any("missing" in line.lower() and "env" in line.lower() for line in log_lines):
        return DiagnosisResult(
            root_cause="Missing required environment variable",
            explanation="Pod state and logs indicate the application is failing during startup because a required environment variable is missing.",
            fix="Add the missing environment variable to the Deployment spec and redeploy the workload.",
            kubectl_command=f"kubectl edit deployment {pod.name if pod else 'deployment-name'} -n {pod.namespace if pod else 'default'}",
            prevention_recommendation="Validate required environment variables in manifests before deployment.",
            confidence=92,
        )

    if pod and pod.status == "CrashLoopBackOff":
        return DiagnosisResult(
            root_cause="Application container is crashing during startup",
            explanation="The pod is restarting repeatedly, which usually means the main process exits soon after launch.",
            fix="Inspect the container entrypoint, environment variables, and application configuration, then redeploy the fixed manifest.",
            kubectl_command=f"kubectl describe pod {pod.name} -n {pod.namespace}",
            prevention_recommendation="Add startup checks and keep probes aligned with application readiness.",
            confidence=80,
        )

    return DiagnosisResult(
        root_cause="Insufficient evidence for a precise root cause",
        explanation="The current evidence does not point to one failure mode with high confidence.",
        fix="Inspect pod descriptions, logs, and recent deployment changes, then retry the investigation.",
        kubectl_command="kubectl get pods -A && kubectl describe pod <pod-name> -n <namespace>",
        prevention_recommendation="Capture stronger runtime signals such as pod descriptions, recent rollout events, and container logs.",
        confidence=55,
    )


def _parse_diagnosis(content: str) -> DiagnosisResult:
    data = json.loads(content)
    confidence = int(data.get("confidence", 0))
    confidence = max(0, min(100, confidence))
    return DiagnosisResult(
        root_cause=str(data.get("root_cause", "Unknown")),
        explanation=str(data.get("explanation", "")),
        fix=str(data.get("fix", "")),
        kubectl_command=str(data.get("kubectl_command", "")),
        prevention_recommendation=str(data.get("prevention_recommendation", "")),
        confidence=confidence,
    )


def reason_about_cluster(investigation: InvestigationResult) -> DiagnosisResult:
    prompt = build_prompt(investigation)
    client = OpenRouterClient(api_key=settings.openrouter_api_key, model=settings.openrouter_model)

    try:
        content = client.complete([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ])
        return _parse_diagnosis(content)
    except Exception as exc:
        logger.error("Falling back to local diagnosis: {}", exc)
        return local_fallback_diagnosis(investigation)
