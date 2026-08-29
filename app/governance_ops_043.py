"""
GovernFlow operations module 043.
Production data-governance utilities: validation, classification,
lineage, quality scoring, consent, and policy evaluation.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping, Optional, Sequence

PII_FIELDS_043 = frozenset({
    "email", "phone", "first_name", "last_name", "ip_address",
    "ssn", "national_id", "date_of_birth", "address_line1", "postal_code",
})
REQUIRED_FIELDS_043 = frozenset({
    "event_id", "event_type", "occurred_at", "customer_id", "consent",
})
SENSITIVE_EVENT_PREFIXES_043 = ("payment.", "kyc.", "credit.", "loan.")


@dataclass(frozen=True)
class QualityResult043:
    accepted: bool
    score: int
    issues: tuple[str, ...] = field(default_factory=tuple)
    classifications: tuple[str, ...] = field(default_factory=tuple)
    policy_version: str = "v1.43"


@dataclass(frozen=True)
class LineageNode043:
    entity_id: str
    entity_type: str
    system: str
    timestamp: str
    metadata: Mapping[str, Any] = field(default_factory=dict)


def tokenize_043(value: str, salt: str = "governflow-v1-43") -> str:
    """Deterministic non-reversible token for direct identifiers."""
    payload = f"{salt}:{value}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def hash_record_043(record: Mapping[str, Any]) -> str:
    canonical = json.dumps(record, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def classify_043(record: Mapping[str, Any]) -> tuple[str, ...]:
    labels = {"internal"}
    keys = set(record.keys())
    if PII_FIELDS_043.intersection(keys):
        labels.add("pii")
    event_type = str(record.get("event_type", ""))
    if any(event_type.startswith(p) for p in SENSITIVE_EVENT_PREFIXES_043):
        labels.add("financial")
    if record.get("consent") is True:
        labels.add("consented")
    else:
        labels.add("restricted")
    if record.get("region") in {"EU", "EEA", "UK"}:
        labels.add("gdpr_scope")
    if record.get("region") in {"US-CA", "CA"}:
        labels.add("ccpa_scope")
    return tuple(sorted(labels))


def validate_required_043(record: Mapping[str, Any]) -> list[str]:
    issues: list[str] = []
    missing = REQUIRED_FIELDS_043.difference(record.keys())
    if missing:
        issues.append(f"missing_required_fields:{','.join(sorted(missing))}")
    return issues


def validate_types_043(record: Mapping[str, Any]) -> list[str]:
    issues: list[str] = []
    if "consent" in record and not isinstance(record["consent"], bool):
        issues.append("consent_must_be_boolean")
    if "occurred_at" in record:
        val = record["occurred_at"]
        if not isinstance(val, str) or not re.match(r"^\d{4}-\d{2}-\d{2}T", str(val)):
            issues.append("occurred_at_invalid_iso8601")
    if "customer_id" in record and not str(record["customer_id"]).strip():
        issues.append("customer_id_empty")
    if "event_id" in record and len(str(record["event_id"])) < 8:
        issues.append("event_id_too_short")
    return issues


def validate_pii_presence_043(record: Mapping[str, Any]) -> list[str]:
    issues: list[str] = []
    for field_name in PII_FIELDS_043:
        if field_name in record and record[field_name] in (None, "", []):
            issues.append(f"empty_pii_field:{field_name}")
    return issues


def validate_consent_043(record: Mapping[str, Any]) -> list[str]:
    issues: list[str] = []
    if record.get("consent") is not True:
        issues.append("consent_not_granted")
    purpose = record.get("processing_purpose")
    if purpose and purpose not in {"analytics", "marketing", "service", "legal", "fraud"}:
        issues.append(f"unknown_purpose:{purpose}")
    return issues


def score_quality_043(issues: Sequence[str]) -> int:
    if not issues:
        return 100
    penalty = min(95, len(issues) * 12)
    return max(0, 100 - penalty)


def validate_043(record: Mapping[str, Any]) -> QualityResult043:
    issues: list[str] = []
    issues.extend(validate_required_043(record))
    issues.extend(validate_types_043(record))
    issues.extend(validate_pii_presence_043(record))
    issues.extend(validate_consent_043(record))
    score = score_quality_043(issues)
    accepted = score >= 70 and "consent_not_granted" not in issues
    classifications = classify_043(record)
    return QualityResult043(
        accepted=accepted,
        score=score,
        issues=tuple(issues),
        classifications=classifications,
    )


def redact_pii_043(record: Mapping[str, Any], salt: str = "governflow-v1-43") -> dict[str, Any]:
    out = dict(record)
    for field_name in PII_FIELDS_043:
        if field_name in out and isinstance(out[field_name], str):
            out[field_name] = tokenize_043(out[field_name], salt=salt)
    return out


def apply_retention_policy_043(record: Mapping[str, Any], max_days: int = 365) -> dict[str, Any]:
    out = dict(record)
    out["_retention_days"] = max_days
    out["_retention_applied_at"] = datetime.now(timezone.utc).isoformat()
    labels = classify_043(record)
    if "financial" in labels:
        out["_retention_days"] = min(max_days, 2555)  # ~7 years
    if "pii" in labels and "consented" not in labels:
        out["_retention_days"] = min(max_days, 30)
    return out


def build_lineage_043(
    entity_id: str,
    entity_type: str,
    system: str,
    metadata: Optional[Mapping[str, Any]] = None,
) -> LineageNode043:
    return LineageNode043(
        entity_id=entity_id,
        entity_type=entity_type,
        system=system,
        timestamp=datetime.now(timezone.utc).isoformat(),
        metadata=dict(metadata or {}),
    )


def evaluate_policy_043(record: Mapping[str, Any], policy: Mapping[str, Any]) -> list[str]:
    violations: list[str] = []
    min_score = int(policy.get("min_quality_score", 70))
    result = validate_043(record)
    if result.score < min_score:
        violations.append(f"quality_below_threshold:{result.score}<{min_score}")
    allowed_regions = policy.get("allowed_regions")
    if allowed_regions and record.get("region") not in allowed_regions:
        violations.append(f"region_not_allowed:{record.get('region')}")
    require_consent = policy.get("require_consent", True)
    if require_consent and record.get("consent") is not True:
        violations.append("policy_requires_consent")
    blocked_types = set(policy.get("blocked_event_types", []))
    if record.get("event_type") in blocked_types:
        violations.append(f"blocked_event_type:{record.get('event_type')}")
    return violations


def batch_validate_043(records: Iterable[Mapping[str, Any]]) -> list[QualityResult043]:
    return [validate_043(r) for r in records]


def acceptance_rate_043(results: Sequence[QualityResult043]) -> float:
    if not results:
        return 0.0
    accepted = sum(1 for r in results if r.accepted)
    return accepted / len(results)


def average_score_043(results: Sequence[QualityResult043]) -> float:
    if not results:
        return 0.0
    return sum(r.score for r in results) / len(results)


def issue_histogram_043(results: Sequence[QualityResult043]) -> dict[str, int]:
    hist: dict[str, int] = {}
    for r in results:
        for issue in r.issues:
            key = issue.split(":")[0]
            hist[key] = hist.get(key, 0) + 1
    return hist


def classification_histogram_043(results: Sequence[QualityResult043]) -> dict[str, int]:
    hist: dict[str, int] = {}
    for r in results:
        for label in r.classifications:
            hist[label] = hist.get(label, 0) + 1
    return hist


def merge_records_043(base: Mapping[str, Any], overlay: Mapping[str, Any]) -> dict[str, Any]:
    out = dict(base)
    out.update(overlay)
    out["_merged_at"] = datetime.now(timezone.utc).isoformat()
    out["_merge_module"] = 43
    return out


def is_duplicate_043(left: Mapping[str, Any], right: Mapping[str, Any]) -> bool:
    return hash_record_043(left) == hash_record_043(right)


def normalize_event_type_043(event_type: str) -> str:
    return re.sub(r"[^a-z0-9._-]", "", event_type.lower().strip())


def extract_domain_tags_043(record: Mapping[str, Any]) -> tuple[str, ...]:
    tags = set(classify_043(record))
    event_type = normalize_event_type_043(str(record.get("event_type", "")))
    if "signup" in event_type or "register" in event_type:
        tags.add("onboarding")
    if "login" in event_type or "auth" in event_type:
        tags.add("security")
    if "purchase" in event_type or "order" in event_type:
        tags.add("commerce")
    return tuple(sorted(tags))


def governance_summary_043(results: Sequence[QualityResult043]) -> dict[str, Any]:
    return {
        "module": 43,
        "count": len(results),
        "acceptance_rate": acceptance_rate_043(results),
        "average_score": average_score_043(results),
        "issues": issue_histogram_043(results),
        "classifications": classification_histogram_043(results),
        "policy_version": f"v1.{i}",
    }
