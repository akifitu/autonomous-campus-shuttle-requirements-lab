"""
quality_checker.py
Autonomous Campus Shuttle Requirements Lab

Performs automated quality analysis on requirements to detect:
  1. Ambiguous language ("adequate", "sufficient", "as required", etc.)
  2. Missing or unknown verification methods
  3. Compound requirements containing "and" / "or" conjunctions
  4. Missing acceptance criteria
  5. Missing rationale text
  6. Untraceable requirements (no parent)
  7. Non-quantified performance claims (vague numbers like "many", "fast", "large")
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Union

from requirement_parser import (
    RequirementParser,
    RequirementsDatabase,
    StakeholderNeed,
    SubsystemRequirement,
    SystemRequirement,
)


# ── Issue Types ───────────────────────────────────────────────────────────────


@dataclass
class QualityIssue:
    requirement_id: str
    issue_type: str          # e.g., "AMBIGUOUS_LANGUAGE", "COMPOUND_REQUIREMENT"
    severity: str            # "ERROR" | "WARNING" | "INFO"
    description: str
    offending_text: str = ""

    def __str__(self) -> str:
        loc = f"[{self.offending_text}]" if self.offending_text else ""
        return f"  {self.severity:8} {self.requirement_id:10} {self.issue_type}: {self.description} {loc}".rstrip()


@dataclass
class QualityReport:
    issues: list[QualityIssue] = field(default_factory=list)

    @property
    def errors(self) -> list[QualityIssue]:
        return [i for i in self.issues if i.severity == "ERROR"]

    @property
    def warnings(self) -> list[QualityIssue]:
        return [i for i in self.issues if i.severity == "WARNING"]

    @property
    def infos(self) -> list[QualityIssue]:
        return [i for i in self.issues if i.severity == "INFO"]

    @property
    def passed(self) -> bool:
        return len(self.errors) == 0

    def summary(self) -> dict:
        by_type: dict[str, int] = {}
        for issue in self.issues:
            by_type[issue.issue_type] = by_type.get(issue.issue_type, 0) + 1

        affected_reqs = {i.requirement_id for i in self.issues}

        return {
            "total_issues": len(self.issues),
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "infos": len(self.infos),
            "affected_requirements": len(affected_reqs),
            "by_issue_type": by_type,
            "passed": self.passed,
        }

    def to_dict_list(self) -> list[dict]:
        return [
            {
                "requirement_id": i.requirement_id,
                "issue_type": i.issue_type,
                "severity": i.severity,
                "description": i.description,
                "offending_text": i.offending_text,
            }
            for i in self.issues
        ]


# ── Quality Checker ───────────────────────────────────────────────────────────


class QualityChecker:
    """
    Automated requirement quality checker.

    Runs a configurable set of checks against all requirements in the database.
    Each check method returns a list of QualityIssue objects.
    """

    # Ambiguous terms that indicate vague, unverifiable requirements
    AMBIGUOUS_TERMS: list[tuple[str, str]] = [
        (r"\badequate\b", "adequate"),
        (r"\bsufficient\b", "sufficient"),
        (r"\bas required\b", "as required"),
        (r"\bappropriate\b", "appropriate"),
        (r"\breasonable\b", "reasonable"),
        (r"\bmaximize\b", "maximize"),
        (r"\bminimize\b", "minimize"),
        (r"\boptimize\b", "optimize"),
        (r"\beasy\b", "easy"),
        (r"\bfriendly\b", "friendly"),
        (r"\brapid\b", "rapid"),
        (r"\bfast\b", "fast"),
        (r"\bslow\b", "slow"),
        (r"\blarge\b", "large"),
        (r"\bsmall\b", "small"),
        (r"\bmany\b", "many"),
        (r"\bfew\b", "few"),
        (r"\bseveral\b", "several"),
        (r"\btimely\b", "timely"),
        (r"\befficient\b", "efficient"),
        (r"\buser.friendly\b", "user-friendly"),
        (r"\bstate.of.the.art\b", "state-of-the-art"),
        (r"\bflexible\b", "flexible"),
        (r"\brobust\b", "robust"),
        (r"\bscalable\b", "scalable"),
        (r"\bsecure\b", "secure"),
        (r"\breliable\b", "reliable"),
        (r"\bif possible\b", "if possible"),
        (r"\bwhere possible\b", "where possible"),
        (r"\bwhen necessary\b", "when necessary"),
        (r"\bto the extent\b", "to the extent"),
    ]

    VALID_VERIFICATION_METHODS = {"Test", "Demonstration", "Inspection", "Analysis"}

    # Conjunctions that suggest compound requirements
    COMPOUND_PATTERNS: list[tuple[str, str]] = [
        (r"\bshall\b.*\band\b.*\bshall\b", "contains multiple 'shall' clauses joined by 'and'"),
        (r"\bshall\b.*\bor\b.*\bshall\b", "contains multiple 'shall' clauses joined by 'or'"),
    ]

    # Vague quantifier patterns (non-numeric)
    VAGUE_QUANTIFIER_PATTERNS: list[tuple[str, str]] = [
        (r"\bminimum\b(?!\s+of\s+\d|\s+\d)", "uses 'minimum' without a numeric value"),
        (r"\bmaximum\b(?!\s+of\s+\d|\s+\d)", "uses 'maximum' without a numeric value"),
        (r"\bat least\b(?!\s+\d)", "uses 'at least' without a numeric value"),
        (r"\bnot more than\b(?!\s+\d)", "uses 'not more than' without a numeric value"),
        (r"\bno less than\b(?!\s+\d)", "uses 'no less than' without a numeric value"),
    ]

    def __init__(self, db: RequirementsDatabase) -> None:
        self.db = db

    # ── Public API ────────────────────────────────────────────────────────────

    def run_all_checks(self) -> QualityReport:
        """Run all quality checks and return a consolidated report."""
        report = QualityReport()

        reqs_to_check = self.db.system_requirements + self.db.subsystem_requirements

        for req in reqs_to_check:
            report.issues.extend(self._check_ambiguous_language(req))
            report.issues.extend(self._check_verification_method(req))
            report.issues.extend(self._check_compound_requirement(req))
            report.issues.extend(self._check_acceptance_criteria(req))
            report.issues.extend(self._check_rationale(req))
            report.issues.extend(self._check_traceability(req))
            report.issues.extend(self._check_vague_quantifiers(req))

        # Check stakeholder needs too (subset of checks)
        for sn in self.db.stakeholder_needs:
            report.issues.extend(self._check_ambiguous_language(sn))
            report.issues.extend(self._check_rationale(sn))

        # Sort by severity then ID
        severity_order = {"ERROR": 0, "WARNING": 1, "INFO": 2}
        report.issues.sort(key=lambda i: (severity_order.get(i.severity, 3), i.requirement_id))

        return report

    # ── Individual Checks ─────────────────────────────────────────────────────

    def _check_ambiguous_language(
        self, req: Union[StakeholderNeed, SystemRequirement, SubsystemRequirement]
    ) -> list[QualityIssue]:
        """Flag requirements containing vague, subjective, or unmeasurable terms."""
        issues = []
        text_lower = req.text.lower()

        for pattern, term in self.AMBIGUOUS_TERMS:
            if re.search(pattern, text_lower):
                issues.append(QualityIssue(
                    requirement_id=req.id,
                    issue_type="AMBIGUOUS_LANGUAGE",
                    severity="WARNING",
                    description=(
                        f"Requirement text contains ambiguous term '{term}'. "
                        "Replace with a measurable, quantified criterion."
                    ),
                    offending_text=term,
                ))
        return issues

    def _check_verification_method(
        self, req: Union[SystemRequirement, SubsystemRequirement]
    ) -> list[QualityIssue]:
        """Flag requirements with missing or invalid verification methods."""
        issues = []

        method = getattr(req, "verification_method", None)
        if not method or method in ("Unknown", "", None):
            issues.append(QualityIssue(
                requirement_id=req.id,
                issue_type="MISSING_VERIFICATION_METHOD",
                severity="ERROR",
                description="Requirement has no verification method defined. Every requirement must be verifiable.",
            ))
        elif method not in self.VALID_VERIFICATION_METHODS:
            issues.append(QualityIssue(
                requirement_id=req.id,
                issue_type="INVALID_VERIFICATION_METHOD",
                severity="ERROR",
                description=(
                    f"Verification method '{method}' is not a recognized value. "
                    f"Must be one of: {sorted(self.VALID_VERIFICATION_METHODS)}"
                ),
                offending_text=method,
            ))
        return issues

    def _check_compound_requirement(
        self, req: Union[SystemRequirement, SubsystemRequirement]
    ) -> list[QualityIssue]:
        """
        Detect compound requirements that specify multiple independent obligations
        in a single statement. These should be split into separate requirements.
        """
        issues = []
        text_lower = req.text.lower()

        for pattern, description in self.COMPOUND_PATTERNS:
            if re.search(pattern, text_lower):
                issues.append(QualityIssue(
                    requirement_id=req.id,
                    issue_type="COMPOUND_REQUIREMENT",
                    severity="WARNING",
                    description=(
                        f"Possible compound requirement: {description}. "
                        "Consider splitting into separate requirements to improve traceability and testability."
                    ),
                ))
                break  # Report once per requirement

        # Secondary check: count 'shall' occurrences
        shall_count = len(re.findall(r"\bshall\b", text_lower))
        if shall_count > 2:
            issues.append(QualityIssue(
                requirement_id=req.id,
                issue_type="COMPOUND_REQUIREMENT",
                severity="WARNING",
                description=(
                    f"Requirement contains {shall_count} 'shall' clauses. "
                    "Requirements with more than 2 'shall' clauses are likely compound requirements."
                ),
                offending_text=f"{shall_count}x 'shall'",
            ))
        return issues

    def _check_acceptance_criteria(
        self, req: Union[SystemRequirement, SubsystemRequirement]
    ) -> list[QualityIssue]:
        """Flag requirements lacking measurable acceptance criteria."""
        issues = []

        criteria = getattr(req, "acceptance_criteria", "")
        if not criteria or len(criteria.strip()) < 20:
            issues.append(QualityIssue(
                requirement_id=req.id,
                issue_type="MISSING_ACCEPTANCE_CRITERIA",
                severity="WARNING",
                description=(
                    "Requirement has no acceptance criteria defined. "
                    "Acceptance criteria define objectively measurable pass/fail conditions."
                ),
            ))
        return issues

    def _check_rationale(
        self, req: Union[StakeholderNeed, SystemRequirement, SubsystemRequirement]
    ) -> list[QualityIssue]:
        """Flag requirements with missing or minimal rationale."""
        issues = []

        rationale = getattr(req, "rationale", "")
        if not rationale or len(rationale.strip()) < 30:
            issues.append(QualityIssue(
                requirement_id=req.id,
                issue_type="MISSING_RATIONALE",
                severity="INFO",
                description=(
                    "Requirement has no rationale or rationale is very brief. "
                    "Rationale explains why the requirement exists and aids impact analysis."
                ),
            ))
        return issues

    def _check_traceability(
        self, req: Union[SystemRequirement, SubsystemRequirement]
    ) -> list[QualityIssue]:
        """Flag requirements with no parent traces."""
        issues = []

        traces = getattr(req, "traces_to", [])
        if not traces:
            issues.append(QualityIssue(
                requirement_id=req.id,
                issue_type="MISSING_PARENT_TRACE",
                severity="ERROR",
                description=(
                    "Requirement has no upward traceability (traces_to is empty). "
                    "Every requirement must trace to at least one parent requirement or stakeholder need."
                ),
            ))
        return issues

    def _check_vague_quantifiers(
        self, req: Union[SystemRequirement, SubsystemRequirement]
    ) -> list[QualityIssue]:
        """Flag quantitative claims that lack associated numeric values."""
        issues = []
        text_lower = req.text.lower()

        for pattern, description in self.VAGUE_QUANTIFIER_PATTERNS:
            if re.search(pattern, text_lower):
                issues.append(QualityIssue(
                    requirement_id=req.id,
                    issue_type="VAGUE_QUANTIFIER",
                    severity="WARNING",
                    description=(
                        f"Requirement {description}. "
                        "Quantifiers must be followed by specific numeric values to be testable."
                    ),
                ))
        return issues


# ── CLI Entry Point ───────────────────────────────────────────────────────────


def main() -> None:
    repo_root = Path(__file__).parent.parent
    requirements_dir = repo_root / "requirements"

    print("Autonomous Campus Shuttle — Requirement Quality Checker")
    print("=" * 60)

    parser = RequirementParser(requirements_dir)
    db = parser.parse_all()

    if parser.parse_errors:
        print("Parse errors — aborting quality check:")
        for err in parser.parse_errors:
            print(f"  ERROR: {err}")
        return

    checker = QualityChecker(db)
    report = checker.run_all_checks()

    # Print all issues
    if report.issues:
        print(f"\nQuality Issues Found ({len(report.issues)} total):")
        print("-" * 60)
        for issue in report.issues:
            print(str(issue))
    else:
        print("\nNo quality issues found. All requirements pass quality checks.")

    # Summary
    summary = report.summary()
    print(f"\n{'=' * 60}")
    print("QUALITY SUMMARY")
    print(f"{'=' * 60}")
    print(f"  Total issues          : {summary['total_issues']}")
    print(f"  Errors                : {summary['errors']}")
    print(f"  Warnings              : {summary['warnings']}")
    print(f"  Informational         : {summary['infos']}")
    print(f"  Affected requirements : {summary['affected_requirements']}")
    print(f"  Overall status        : {'PASS' if summary['passed'] else 'FAIL'}")

    print(f"\nBy Issue Type:")
    for issue_type, count in sorted(summary["by_issue_type"].items()):
        print(f"  {issue_type:35}: {count}")

    # Exit code for CI
    import sys
    if not report.passed:
        print(f"\nQuality check FAILED: {summary['errors']} error(s) found.")
        sys.exit(1)
    else:
        print(f"\nQuality check PASSED (with {summary['warnings']} warning(s)).")
        sys.exit(0)


if __name__ == "__main__":
    main()
