from __future__ import annotations

import subprocess
from dataclasses import dataclass

from loguru import logger

from app.core.config import settings


@dataclass(slots=True)
class KubectlExecutor:
    kubeconfig_path: str = settings.kubeconfig_path

    def run(self, args: list[str], timeout: int = 30) -> dict[str, object]:
        command = ["kubectl"]
        if self.kubeconfig_path:
            command.extend(["--kubeconfig", self.kubeconfig_path])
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
