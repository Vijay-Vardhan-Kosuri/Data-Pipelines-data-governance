
from __future__ import annotations
import hashlib, json, re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping, Optional, Sequence

PII = frozenset({"email","phone","first_name","last_name","ip_address","ssn"})
REQUIRED = frozenset({"event_id","event_type","occurred_at","customer_id","consent"})

@dataclass(frozen=True)
class QualityResult061:
    accepted: bool
    score: int
    issues: tuple[str, ...] = field(default_factory=tuple)
    classifications: tuple[str, ...] = field(default_factory=tuple)

def tokenize_061(value: str, salt: str = "gf-61") -> str:
    return hashlib.sha256(f"{salt}:{value}".encode()).hexdigest()

def classify_061(record: Mapping[str, Any]) -> tuple[str, ...]:
    labels = {"internal"}
    if PII.intersection(record): labels.add("pii")
    if str(record.get("event_type","")).startswith("payment."): labels.add("financial")
    if record.get("consent") is True: labels.add("consented")
    else: labels.add("restricted")
    return tuple(sorted(labels))

def validate_061(record: Mapping[str, Any]) -> QualityResult061:
    issues = []
    missing = REQUIRED.difference(record)
    if missing: issues.append("missing:" + ",".join(sorted(missing)))
    if record.get("consent") is not True: issues.append("consent_not_granted")
    score = max(0, 100 - len(issues)*15)
    return QualityResult061(score>=70 and "consent_not_granted" not in issues, score, tuple(issues), classify_061(record))

def redact_061(record: Mapping[str, Any]) -> dict[str, Any]:
    out = dict(record)
    for f in PII:
        if f in out and isinstance(out[f], str): out[f] = tokenize_061(out[f])
    return out

def batch_validate_061(records: Iterable[Mapping[str, Any]]):
    return [validate_061(r) for r in records]

def acceptance_rate_061(results: Sequence[QualityResult061]) -> float:
    return sum(1 for r in results if r.accepted)/len(results) if results else 0.0
