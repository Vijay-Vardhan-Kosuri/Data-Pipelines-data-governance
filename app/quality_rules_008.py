"""
Data quality rule engine module 008.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence


@dataclass(frozen=True)
class RuleResult008:
    rule_id: str
    passed: bool
    message: str
    severity: str = "warning"


@dataclass
class QualityRule008:
    rule_id: str
    name: str
    severity: str
    description: str
    evaluator: Callable[[Mapping[str, Any]], bool]
    failure_message: str

    def evaluate(self, record: Mapping[str, Any]) -> RuleResult008:
        try:
            ok = bool(self.evaluator(record))
        except Exception as exc:  # noqa: BLE001
            return RuleResult008(self.rule_id, False, f"rule_error:{exc}", "error")
        if ok:
            return RuleResult008(self.rule_id, True, "ok", self.severity)
        return RuleResult008(self.rule_id, False, self.failure_message, self.severity)


class RuleEngine008:
    def __init__(self, rules: Sequence[QualityRule008] | None = None) -> None:
        self.rules: list[QualityRule008] = list(rules or [])

    def add_rule(self, rule: QualityRule008) -> None:
        self.rules.append(rule)

    def evaluate_record(self, record: Mapping[str, Any]) -> list[RuleResult008]:
        return [rule.evaluate(record) for rule in self.rules]

    def evaluate_batch(self, records: Sequence[Mapping[str, Any]]) -> list[list[RuleResult008]]:
        return [self.evaluate_record(r) for r in records]

    def failing_rules(self, record: Mapping[str, Any]) -> list[RuleResult008]:
        return [r for r in self.evaluate_record(record) if not r.passed]

    def pass_rate(self, records: Sequence[Mapping[str, Any]]) -> float:
        if not records or not self.rules:
            return 0.0
        total = 0
        passed = 0
        for record in records:
            results = self.evaluate_record(record)
            total += len(results)
            passed += sum(1 for r in results if r.passed)
        return passed / total if total else 0.0


def default_rules_008() -> list[QualityRule008]:
    return [
        QualityRule008(
            rule_id=f"REQ-EVENT-ID-008",
            name="event_id_present",
            severity="error",
            description="event_id must be present and non-empty",
            evaluator=lambda r: bool(str(r.get("event_id", "")).strip()),
            failure_message="event_id_missing",
        ),
        QualityRule008(
            rule_id=f"REQ-CUSTOMER-ID-008",
            name="customer_id_present",
            severity="error",
            description="customer_id must be present",
            evaluator=lambda r: bool(str(r.get("customer_id", "")).strip()),
            failure_message="customer_id_missing",
        ),
        QualityRule008(
            rule_id=f"REQ-CONSENT-008",
            name="consent_true",
            severity="error",
            description="consent must be true for processing",
            evaluator=lambda r: r.get("consent") is True,
            failure_message="consent_not_true",
        ),
        QualityRule008(
            rule_id=f"FMT-EVENT-TYPE-008",
            name="event_type_format",
            severity="warning",
            description="event_type should contain a domain prefix",
            evaluator=lambda r: "." in str(r.get("event_type", "")),
            failure_message="event_type_missing_prefix",
        ),
        QualityRule008(
            rule_id=f"PII-EMAIL-008",
            name="email_format_when_present",
            severity="warning",
            description="email must look like an email when present",
            evaluator=lambda r: ("email" not in r) or ("@" in str(r.get("email", ""))),
            failure_message="email_invalid_format",
        ),
    ]


def build_engine_008() -> RuleEngine008:
    engine = RuleEngine008()
    for rule in default_rules_008():
        engine.add_rule(rule)
    return engine


def severity_counts_008(results: Sequence[RuleResult008]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for r in results:
        if not r.passed:
            counts[r.severity] = counts.get(r.severity, 0) + 1
    return counts
