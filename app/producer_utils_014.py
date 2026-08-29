"""
Kafka producer utilities module 014.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Mapping


def build_event_014(
    event_type: str,
    customer_id: str,
    consent: bool = True,
    **extra: Any,
) -> dict[str, Any]:
    payload = {
        "event_id": str(uuid.uuid4()),
        "event_type": event_type,
        "customer_id": customer_id,
        "occurred_at": datetime.now(timezone.utc).isoformat(),
        "consent": consent,
        "producer_module": 14,
    }
    payload.update(extra)
    return payload


def serialize_event_014(event: Mapping[str, Any]) -> bytes:
    return json.dumps(event, default=str).encode("utf-8")


def deserialize_event_014(raw: bytes) -> dict[str, Any]:
    return json.loads(raw.decode("utf-8"))


def validate_producer_payload_014(event: Mapping[str, Any]) -> list[str]:
    issues: list[str] = []
    for key in ("event_id", "event_type", "customer_id", "occurred_at", "consent"):
        if key not in event:
            issues.append(f"missing:{key}")
    return issues
