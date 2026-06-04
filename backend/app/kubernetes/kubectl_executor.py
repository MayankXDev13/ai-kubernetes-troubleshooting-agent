from __future__ import annotations

import subprocess
from dataclasses import dataclass

from loguru import logger

from app.core.config import settings


@dataclass(slots=True)
class KubectlExecutor:
    kubeconfig_path: str = settings.kubeconfig_path
    context: str | None = None
    # context field defined above (duplicate removed)

    def run(self, args: list[str], timeout: int = 30) -> dict[str, object]:
        command = ["kubectl"]
        if self.kubeconfig_path:
            command.extend(["--kubeconfig", self.kubeconfig_path])
        if self.context:
            command.extend(["--context", self.context])
        command.extend(args)

        logger.info("Running kubectl command: {}", " ".join(command))

        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            logger.warning("kubectl command timed out: {}", " ".join(command))
            return {
                "command": command,
                "returncode": 124,
                "stdout": exc.stdout or "",
                "stderr": exc.stderr or "kubectl command timed out",
                "success": False,
            }
        except FileNotFoundError:
            logger.error("kubectl not found on PATH")
            return {
                "command": command,
                "returncode": 127,
                "stdout": "",
                "stderr": "kubectl executable not found",
                "success": False,
            }

        success = completed.returncode == 0
        if not success:
            logger.warning(
                "kubectl command failed with code {}: {}",
                completed.returncode,
                " ".join(command),
            )

        return {
            "command": command,
            "returncode": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
            "success": success,
        }
    def list_contexts(self) -> list[str]:
        """Return list of kubeconfig contexts."""
        result = self.run(["config", "get-contexts", "-o", "name"], timeout=30)
        if not result["success"]:
            logger.error("Failed to list contexts: {}", result.get("stderr"))
            return []
        return (result.get("stdout") or "").splitlines()
