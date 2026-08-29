
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

@dataclass(frozen=True)
class PolicyDecision099:
    allowed: bool
    reasons: tuple[str, ...] = field(default_factory=tuple)
    policy_id: str = "POL-099"

def evaluate_region_099(record: Mapping[str, Any], allowed: Sequence[str]) -> list[str]:
    region = record.get("region")
    if allowed and region not in allowed:
        return [f"region_blocked:{region}"]
    return []

def evaluate_consent_099(record: Mapping[str, Any], required: bool = True) -> list[str]:
    if required and record.get("consent") is not True:
        return ["consent_required"]
    return []

def evaluate_purpose_099(record: Mapping[str, Any], allowed_purposes: Sequence[str]) -> list[str]:
    purpose = record.get("processing_purpose")
    if purpose and allowed_purposes and purpose not in allowed_purposes:
        return [f"purpose_blocked:{purpose}"]
    return []

def evaluate_event_type_099(record: Mapping[str, Any], blocked: Sequence[str]) -> list[str]:
    et = record.get("event_type")
    if et in blocked:
        return [f"event_type_blocked:{et}"]
    return []

def decide_099(record: Mapping[str, Any], policy: Mapping[str, Any]) -> PolicyDecision099:
    reasons: list[str] = []
    reasons += evaluate_region_099(record, policy.get("allowed_regions", []))
    reasons += evaluate_consent_099(record, policy.get("require_consent", True))
    reasons += evaluate_purpose_099(record, policy.get("allowed_purposes", []))
    reasons += evaluate_event_type_099(record, policy.get("blocked_event_types", []))
    return PolicyDecision099(allowed=len(reasons)==0, reasons=tuple(reasons))

def batch_decide_099(records: Sequence[Mapping[str, Any]], policy: Mapping[str, Any]):
    return [decide_099(r, policy) for r in records]

def allow_rate_099(decisions: Sequence[PolicyDecision099]) -> float:
    return sum(1 for d in decisions if d.allowed)/len(decisions) if decisions else 0.0
