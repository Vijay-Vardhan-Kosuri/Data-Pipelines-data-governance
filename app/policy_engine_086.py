
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

@dataclass(frozen=True)
class PolicyDecision086:
    allowed: bool
    reasons: tuple[str, ...] = field(default_factory=tuple)
    policy_id: str = "POL-086"

def evaluate_region_086(record: Mapping[str, Any], allowed: Sequence[str]) -> list[str]:
    region = record.get("region")
    if allowed and region not in allowed:
        return [f"region_blocked:{region}"]
    return []

def evaluate_consent_086(record: Mapping[str, Any], required: bool = True) -> list[str]:
    if required and record.get("consent") is not True:
        return ["consent_required"]
    return []

def evaluate_purpose_086(record: Mapping[str, Any], allowed_purposes: Sequence[str]) -> list[str]:
    purpose = record.get("processing_purpose")
    if purpose and allowed_purposes and purpose not in allowed_purposes:
        return [f"purpose_blocked:{purpose}"]
    return []

def evaluate_event_type_086(record: Mapping[str, Any], blocked: Sequence[str]) -> list[str]:
    et = record.get("event_type")
    if et in blocked:
        return [f"event_type_blocked:{et}"]
    return []

def decide_086(record: Mapping[str, Any], policy: Mapping[str, Any]) -> PolicyDecision086:
    reasons: list[str] = []
    reasons += evaluate_region_086(record, policy.get("allowed_regions", []))
    reasons += evaluate_consent_086(record, policy.get("require_consent", True))
    reasons += evaluate_purpose_086(record, policy.get("allowed_purposes", []))
    reasons += evaluate_event_type_086(record, policy.get("blocked_event_types", []))
    return PolicyDecision086(allowed=len(reasons)==0, reasons=tuple(reasons))

def batch_decide_086(records: Sequence[Mapping[str, Any]], policy: Mapping[str, Any]):
    return [decide_086(r, policy) for r in records]

def allow_rate_086(decisions: Sequence[PolicyDecision086]) -> float:
    return sum(1 for d in decisions if d.allowed)/len(decisions) if decisions else 0.0
