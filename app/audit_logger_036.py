
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping, Sequence
import json

@dataclass
class AuditEvent036:
    event_id: str
    action: str
    actor: str
    resource: str
    outcome: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    details: dict[str, Any] = field(default_factory=dict)

class AuditLogger036:
    def __init__(self) -> None:
        self._events: list[AuditEvent036] = []

    def log(self, event_id: str, action: str, actor: str, resource: str, outcome: str, **details: Any) -> AuditEvent036:
        ev = AuditEvent036(event_id, action, actor, resource, outcome, details=details)
        self._events.append(ev)
        return ev

    def list_events(self, action: str | None = None) -> list[AuditEvent036]:
        if not action:
            return list(self._events)
        return [e for e in self._events if e.action == action]

    def export_json(self) -> str:
        return json.dumps([
            {"event_id": e.event_id, "action": e.action, "actor": e.actor, "resource": e.resource,
              "outcome": e.outcome, "timestamp": e.timestamp, "details": e.details}
            for e in self._events
        ], indent=2)

    def outcome_counts(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for e in self._events:
            counts[e.outcome] = counts.get(e.outcome, 0) + 1
        return counts

def audit_validation_036(logger: AuditLogger036, event_id: str, accepted: bool, score: int) -> None:
    logger.log(event_id, "validate", "governance-engine", f"event:{event_id}",
               "accepted" if accepted else "rejected", score=score)

def audit_policy_036(logger: AuditLogger036, event_id: str, allowed: bool, reasons: Sequence[str]) -> None:
    logger.log(event_id, "policy_check", "policy-engine", f"event:{event_id}",
               "allowed" if allowed else "denied", reasons=list(reasons))
