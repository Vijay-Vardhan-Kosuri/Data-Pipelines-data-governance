from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

PII_FIELDS = frozenset({"email", "phone", "first_name", "last_name", "ip_address"})
REQUIRED_FIELDS = frozenset({"event_id", "event_type", "occurred_at", "customer_id", "consent"})


@dataclass(frozen=True)
class QualityResult:
    accepted: bool
    score: int
    issues: tuple[str, ...] = field(default_factory=tuple)
    classifications: tuple[str, ...] = field(default_factory=tuple)


def tokenize(value: str, salt: str = "governflow-v1") -> str:
    """Create a deterministic non-reversible token for a direct identifier."""
    return hashlib.sha256(f"{salt}:{value}".encode("utf-8")).hexdigest()


def classify(record: dict[str, Any]) -> tuple[str, ...]:
    labels = {"internal"}
    if PII_FIELDS.intersection(record):
        labels.add("pii")
    if record.get("event_type", "").startswith("payment."):
        labels.add("financial")
    return tuple(sorted(labels))


def validate(record: dict[str, Any]) -> QualityResult:
    issues: list[str] = []
    missing = REQUIRED_FIELDS.difference(record)
    if missing:
        issues.append(f"missing_required_fields:{','.join(sorted(missing))}")
    if record.get("consent") is not True:
        issues.append("consent_not_granted")
    if not isinstance(record.get("customer_id", ""), str) or not record.get("customer_id"):
        issues.append("invalid_customer_id")
    if not isinstance(record.get("event_type", ""), str) or "." not in record.get("event_type", ""):
        issues.append("invalid_event_type")
    score = max(0, 100 - (len(issues) * 25))
    return QualityResult(not issues, score, tuple(issues), classify(record))


def govern(record: dict[str, Any], actor: str = "pipeline") -> dict[str, Any]:
    """Validate, classify, protect PII, and attach an auditable governance envelope."""
    result = validate(record)
    protected = dict(record)
    for field_name in PII_FIELDS.intersection(protected):
        if protected[field_name] is not None:
            protected[field_name] = tokenize(str(protected[field_name]))
    protected["governance"] = {
        "status": "accepted" if result.accepted else "quarantined",
        "quality_score": result.score,
        "issues": list(result.issues),
        "classifications": list(result.classifications),
        "governed_at": datetime.now(UTC).isoformat(),
        "actor": actor,
    }
    return protected


def audit_event(record: dict[str, Any], action: str) -> str:
    return json.dumps({"event_id": record.get("event_id"), "action": action, "record": record}, sort_keys=True, default=str)
