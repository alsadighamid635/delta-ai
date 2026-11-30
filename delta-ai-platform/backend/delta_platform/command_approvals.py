"""Short-lived, one-time approval records for model-proposed commands."""
from __future__ import annotations

import secrets
import threading
import time
from typing import Any


class CommandProposalRegistry:
    """Keep proposed commands server-side until approved or expired."""

    def __init__(self, ttl_seconds: int = 180):
        self.ttl_seconds = ttl_seconds
        self._items: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()

    def _expire(self) -> None:
        now = time.monotonic()
        expired = [key for key, item in self._items.items() if item["expires_at"] <= now]
        for key in expired:
            self._items.pop(key, None)

    def create(self, classification: dict[str, Any]) -> dict[str, Any]:
        command = classification.get("command")
        if not classification.get("recognized") or not isinstance(command, str) or not command:
            raise ValueError("Only recognized model commands can become proposals.")
        proposal_id = secrets.token_urlsafe(24)
        with self._lock:
            self._expire()
            self._items[proposal_id] = {
                "id": proposal_id,
                "intent": classification["intent"],
                "command": command,
                "description": classification["description"],
                "confidence": float(classification["confidence"]),
                "expires_at": time.monotonic() + self.ttl_seconds,
            }
        return {
            "id": proposal_id,
            "intent": classification["intent"],
            "command": command,
            "description": classification["description"],
            "confidence": float(classification["confidence"]),
            "expires_in_seconds": self.ttl_seconds,
        }

    def consume(self, proposal_id: str) -> dict[str, Any] | None:
        with self._lock:
            self._expire()
            return self._items.pop(proposal_id, None)

    def discard(self, proposal_id: str) -> bool:
        with self._lock:
            return self._items.pop(proposal_id, None) is not None
