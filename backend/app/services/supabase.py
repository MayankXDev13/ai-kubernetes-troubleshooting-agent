from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import httpx

from app.core.config import settings


@dataclass(slots=True)
class SupabaseService:
    url: str = settings.supabase_url
    service_role_key: str = settings.supabase_service_role_key
    timeout_seconds: float = 10.0

    def _enabled(self) -> bool:
        return bool(self.url and self.service_role_key)

    def _headers(self) -> dict[str, str]:
        return {
            "apikey": self.service_role_key,
            "Authorization": f"Bearer {self.service_role_key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }

    def insert_investigation(self, user_id: str, namespace: str | None) -> dict[str, Any] | None:
        if not self._enabled():
            return None
        payload = [{"user_id": user_id, "namespace": namespace, "status": "running"}]
        with httpx.Client(timeout=self.timeout_seconds) as client:
            response = client.post(f"{self.url}/rest/v1/investigations", headers=self._headers(), json=payload)
            response.raise_for_status()
            data = response.json()
            return data[0] if data else None

    def insert_event(self, investigation_id: str, step: str, status: str) -> None:
        if not self._enabled():
            return
        payload = [{"investigation_id": investigation_id, "step": step, "status": status}]
        with httpx.Client(timeout=self.timeout_seconds) as client:
            client.post(f"{self.url}/rest/v1/investigation_events", headers=self._headers(), json=payload).raise_for_status()

    def update_investigation(self, investigation_id: str, fields: dict[str, Any]) -> None:
        if not self._enabled():
            return
        with httpx.Client(timeout=self.timeout_seconds) as client:
            client.patch(
                f"{self.url}/rest/v1/investigations?id=eq.{investigation_id}",
                headers=self._headers(),
                json=fields,
            ).raise_for_status()


def serialize_date(value: datetime | None) -> str | None:
    return value.isoformat() if value else None
