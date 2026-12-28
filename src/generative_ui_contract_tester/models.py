"""Data models for findings and validation reports."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum


class Severity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"

    @property
    def rank(self) -> int:
        return {"info": 0, "warning": 1, "error": 2}[self.value]


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: Severity
    category: str
    path: str
    message: str
    suggestion: str = ""
    component: str = ""

    def to_dict(self) -> dict:
        data = asdict(self)
        data["severity"] = self.severity.value
        return data


@dataclass
class Report:
    spec_id: str
    title: str
    findings: list[Finding] = field(default_factory=list)
    node_count: int = 0
    max_depth: int = 0
    source: str = ""

    @property
    def errors(self) -> int:
        return sum(1 for f in self.findings if f.severity is Severity.ERROR)

    @property
    def warnings(self) -> int:
        return sum(1 for f in self.findings if f.severity is Severity.WARNING)

    @property
    def infos(self) -> int:
        return sum(1 for f in self.findings if f.severity is Severity.INFO)

    @property
    def score(self) -> int:
        """0-100 score. Deductions are capped per rule so one repeated
        mistake cannot hide every other signal in the report."""
        per_rule: dict[str, int] = {}
        weights = {Severity.ERROR: 9, Severity.WARNING: 4, Severity.INFO: 1}
        for finding in self.findings:
            per_rule[finding.rule_id] = per_rule.get(finding.rule_id, 0) + weights[finding.severity]
        deduction = sum(min(points, 27) for points in per_rule.values())
        return max(0, 100 - deduction)

    @property
    def grade(self) -> str:
        score = self.score
        if score >= 95:
            return "A"
        if score >= 85:
            return "B"
        if score >= 70:
            return "C"
        if score >= 50:
            return "D"
        return "F"

    def gate_passes(self, fail_on: str = "error", min_score: int = 0) -> bool:
        if self.score < min_score:
            return False
        if fail_on == "never":
            return True
        threshold = Severity(fail_on).rank
        return all(f.severity.rank < threshold for f in self.findings)

    def to_dict(self) -> dict:
        return {
            "spec_id": self.spec_id,
            "title": self.title,
            "source": self.source,
            "score": self.score,
            "grade": self.grade,
            "node_count": self.node_count,
            "max_depth": self.max_depth,
            "summary": {"errors": self.errors, "warnings": self.warnings, "info": self.infos,
                        "total": len(self.findings)},
            "findings": [f.to_dict() for f in self.findings],
        }
