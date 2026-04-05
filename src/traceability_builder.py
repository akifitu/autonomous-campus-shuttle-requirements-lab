"""
traceability_builder.py
Autonomous Campus Shuttle Requirements Lab

Builds a complete bidirectional traceability matrix linking:
  Stakeholder Needs -> System Requirements -> Subsystem Requirements -> Test Cases

Detects and reports:
  - Orphaned requirements (no traces to parent level)
  - Untested requirements (no test case coverage)
  - Untraceable test cases (reference non-existent requirements)
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml

from requirement_parser import (
    RequirementParser,
    RequirementsDatabase,
    StakeholderNeed,
    SubsystemRequirement,
    SystemRequirement,
)


# ── Data Classes ──────────────────────────────────────────────────────────────


@dataclass
class TestCase:
    id: str
    title: str
    type: str
    requirement_ids: list[str]
    objective: str
    pass_criteria: str | list = ""
    estimated_duration_minutes: int = 0

    def __post_init__(self) -> None:
        if isinstance(self.pass_criteria, list):
            self.pass_criteria = " ".join(self.pass_criteria)


@dataclass
class TraceLink:
    """A single traceability link between two entities."""
    source_id: str
    target_id: str
    link_type: str  # "SN->SR", "SR->SUB", "SR->TC", "SUB->TC"


@dataclass
class TraceabilityMatrix:
    """
    Complete traceability data structure.

    Provides forward and backward trace lookups at every level.
    """

    # Raw lists
    stakeholder_needs: list[StakeholderNeed] = field(default_factory=list)
    system_requirements: list[SystemRequirement] = field(default_factory=list)
    subsystem_requirements: list[SubsystemRequirement] = field(default_factory=list)
    test_cases: list[TestCase] = field(default_factory=list)

    # Forward trace maps (parent -> children)
    sn_to_sr: dict[str, list[str]] = field(default_factory=dict)
    sr_to_sub: dict[str, list[str]] = field(default_factory=dict)
    sr_to_tc: dict[str, list[str]] = field(default_factory=dict)
    sub_to_tc: dict[str, list[str]] = field(default_factory=dict)

    # Backward trace maps (child -> parents)
    sr_to_sn: dict[str, list[str]] = field(default_factory=dict)
    sub_to_sr: dict[str, list[str]] = field(default_factory=dict)
    tc_to_req: dict[str, list[str]] = field(default_factory=dict)

    # Coverage flags
    orphaned_sr: list[str] = field(default_factory=list)    # SR with no SN parent
    orphaned_sub: list[str] = field(default_factory=list)   # SUB with no SR parent
    untested_sr: list[str] = field(default_factory=list)    # SR with no test coverage
    untested_sub: list[str] = field(default_factory=list)   # SUB with no test coverage
    unknown_tc_reqs: list[str] = field(default_factory=list) # TC references unknown req


# ── Builder ───────────────────────────────────────────────────────────────────


class TraceabilityBuilder:
    """
    Builds the complete traceability matrix from parsed requirements and test cases.

    Usage:
        parser = RequirementParser("requirements/")
        db = parser.parse_all()
        builder = TraceabilityBuilder(db, test_cases_path="verification/test_cases.yaml")
        matrix = builder.build()
        summary = builder.to_json_summary(matrix)
    """

    def __init__(self, db: RequirementsDatabase, test_cases_path: str | Path) -> None:
        self.db = db
        self.test_cases_path = Path(test_cases_path)
        self._warnings: list[str] = []

    # ── Public API ────────────────────────────────────────────────────────────

    def build(self) -> TraceabilityMatrix:
        matrix = TraceabilityMatrix(
            stakeholder_needs=self.db.stakeholder_needs,
            system_requirements=self.db.system_requirements,
            subsystem_requirements=self.db.subsystem_requirements,
        )

        # Load test cases
        matrix.test_cases = self._load_test_cases()

        # Build forward + backward maps
        self._build_sn_sr_links(matrix)
        self._build_sr_sub_links(matrix)
        self._build_tc_links(matrix)

        # Coverage analysis
        self._analyze_coverage(matrix)

        return matrix

    def to_json_summary(self, matrix: TraceabilityMatrix) -> dict:
        """Convert the traceability matrix to a JSON-serializable summary dict."""
        all_req_ids = {req.id for req in self.db.all_requirements}
        tested_srs = set(matrix.sr_to_tc.keys())
        tested_subs = set(matrix.sub_to_tc.keys())

        sr_ids = {sr.id for sr in matrix.system_requirements}
        sub_ids = {sub.id for sub in matrix.subsystem_requirements}

        sr_coverage = len(tested_srs & sr_ids) / max(len(sr_ids), 1) * 100
        sub_coverage = len(tested_subs & sub_ids) / max(len(sub_ids), 1) * 100

        return {
            "summary": {
                "total_stakeholder_needs": len(matrix.stakeholder_needs),
                "total_system_requirements": len(matrix.system_requirements),
                "total_subsystem_requirements": len(matrix.subsystem_requirements),
                "total_test_cases": len(matrix.test_cases),
                "sr_test_coverage_pct": round(sr_coverage, 1),
                "sub_test_coverage_pct": round(sub_coverage, 1),
            },
            "forward_traces": {
                "sn_to_sr": {k: v for k, v in sorted(matrix.sn_to_sr.items())},
                "sr_to_sub": {k: v for k, v in sorted(matrix.sr_to_sub.items())},
                "sr_to_tc": {k: v for k, v in sorted(matrix.sr_to_tc.items())},
                "sub_to_tc": {k: v for k, v in sorted(matrix.sub_to_tc.items())},
            },
            "backward_traces": {
                "sr_to_sn": {k: v for k, v in sorted(matrix.sr_to_sn.items())},
                "sub_to_sr": {k: v for k, v in sorted(matrix.sub_to_sr.items())},
                "tc_to_req": {k: v for k, v in sorted(matrix.tc_to_req.items())},
            },
            "coverage_issues": {
                "orphaned_system_requirements": sorted(matrix.orphaned_sr),
                "orphaned_subsystem_requirements": sorted(matrix.orphaned_sub),
                "untested_system_requirements": sorted(matrix.untested_sr),
                "untested_subsystem_requirements": sorted(matrix.untested_sub),
                "test_cases_referencing_unknown_requirements": sorted(matrix.unknown_tc_reqs),
            },
            "warnings": self._warnings,
        }

    def print_matrix_table(self, matrix: TraceabilityMatrix) -> None:
        """Print a human-readable traceability table to stdout."""
        print("\n" + "=" * 80)
        print("FORWARD TRACEABILITY: Stakeholder Need -> System Requirement")
        print("=" * 80)
        sn_by_id = {sn.id: sn for sn in matrix.stakeholder_needs}
        sr_by_id = {sr.id: sr for sr in matrix.system_requirements}

        for sn in matrix.stakeholder_needs:
            sr_list = matrix.sn_to_sr.get(sn.id, [])
            print(f"\n  {sn.id}: {sn.title}")
            if sr_list:
                for sr_id in sr_list:
                    sr = sr_by_id.get(sr_id)
                    title = sr.title if sr else "UNKNOWN"
                    print(f"    -> {sr_id}: {title}")
            else:
                print(f"    ! No system requirements trace to this need")

        print("\n" + "=" * 80)
        print("FORWARD TRACEABILITY: System Requirement -> Test Cases")
        print("=" * 80)
        for sr in matrix.system_requirements:
            tc_list = matrix.sr_to_tc.get(sr.id, [])
            status = "COVERED" if tc_list else "NO TEST COVERAGE"
            print(f"\n  {sr.id} [{sr.priority}]: {sr.title} -- {status}")
            for tc_id in tc_list:
                print(f"    -> {tc_id}")

        print("\n" + "=" * 80)
        print("COVERAGE ISSUES")
        print("=" * 80)
        issues = [
            ("Orphaned System Requirements", matrix.orphaned_sr),
            ("Orphaned Subsystem Requirements", matrix.orphaned_sub),
            ("Untested System Requirements", matrix.untested_sr),
            ("Untested Subsystem Requirements", matrix.untested_sub),
        ]
        any_issue = False
        for label, items in issues:
            if items:
                any_issue = True
                print(f"\n  {label} ({len(items)}):")
                for item in items:
                    print(f"    - {item}")
        if not any_issue:
            print("\n  No coverage issues found. Full traceability achieved.")

    @property
    def warnings(self) -> list[str]:
        return list(self._warnings)

    # ── Internal Builders ─────────────────────────────────────────────────────

    def _load_test_cases(self) -> list[TestCase]:
        if not self.test_cases_path.exists():
            self._warnings.append(f"Test cases file not found: {self.test_cases_path}")
            return []

        with open(self.test_cases_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)

        test_cases = []
        for raw in data.get("test_cases", []):
            try:
                tc = TestCase(
                    id=raw["id"],
                    title=raw["title"],
                    type=raw.get("type", "Test"),
                    requirement_ids=raw.get("requirement_ids", []),
                    objective=raw.get("objective", "").strip(),
                    pass_criteria=raw.get("pass_criteria", ""),
                    estimated_duration_minutes=raw.get("estimated_duration_minutes", 0),
                )
                test_cases.append(tc)
            except (KeyError, TypeError) as exc:
                self._warnings.append(f"Error parsing test case {raw.get('id', '?')}: {exc}")
        return test_cases

    def _build_sn_sr_links(self, matrix: TraceabilityMatrix) -> None:
        """Build SN -> SR and SR -> SN maps from SR traces_to fields."""
        sn_ids = {sn.id for sn in matrix.stakeholder_needs}

        for sr in matrix.system_requirements:
            # Backward: SR -> which SNs it traces to
            matrix.sr_to_sn[sr.id] = list(sr.traces_to)

            # Forward: SN -> which SRs reference it
            for sn_id in sr.traces_to:
                if sn_id not in sn_ids:
                    self._warnings.append(
                        f"[{sr.id}] traces_to '{sn_id}' which does not exist in stakeholder needs."
                    )
                if sn_id not in matrix.sn_to_sr:
                    matrix.sn_to_sr[sn_id] = []
                if sr.id not in matrix.sn_to_sr[sn_id]:
                    matrix.sn_to_sr[sn_id].append(sr.id)

    def _build_sr_sub_links(self, matrix: TraceabilityMatrix) -> None:
        """Build SR -> SUB and SUB -> SR maps from SUB traces_to fields."""
        sr_ids = {sr.id for sr in matrix.system_requirements}

        for sub in matrix.subsystem_requirements:
            # Backward: SUB -> which SRs it traces to
            matrix.sub_to_sr[sub.id] = list(sub.traces_to)

            # Forward: SR -> which SUBs reference it
            for sr_id in sub.traces_to:
                if sr_id not in sr_ids:
                    self._warnings.append(
                        f"[{sub.id}] traces_to '{sr_id}' which does not exist in system requirements."
                    )
                if sr_id not in matrix.sr_to_sub:
                    matrix.sr_to_sub[sr_id] = []
                if sub.id not in matrix.sr_to_sub[sr_id]:
                    matrix.sr_to_sub[sr_id].append(sub.id)

    def _build_tc_links(self, matrix: TraceabilityMatrix) -> None:
        """Build TC -> req and req -> TC maps from test case requirement_ids."""
        all_req_ids = {req.id for req in self.db.all_requirements}
        sr_ids = {sr.id for sr in matrix.system_requirements}
        sub_ids = {sub.id for sub in matrix.subsystem_requirements}

        for tc in matrix.test_cases:
            matrix.tc_to_req[tc.id] = list(tc.requirement_ids)

            for req_id in tc.requirement_ids:
                if req_id not in all_req_ids:
                    self._warnings.append(
                        f"[{tc.id}] references requirement '{req_id}' which does not exist."
                    )
                    matrix.unknown_tc_reqs.append(f"{tc.id}->{req_id}")
                    continue

                # SR -> TC forward map
                if req_id in sr_ids:
                    if req_id not in matrix.sr_to_tc:
                        matrix.sr_to_tc[req_id] = []
                    if tc.id not in matrix.sr_to_tc[req_id]:
                        matrix.sr_to_tc[req_id].append(tc.id)

                # SUB -> TC forward map
                if req_id in sub_ids:
                    if req_id not in matrix.sub_to_tc:
                        matrix.sub_to_tc[req_id] = []
                    if tc.id not in matrix.sub_to_tc[req_id]:
                        matrix.sub_to_tc[req_id].append(tc.id)

    def _analyze_coverage(self, matrix: TraceabilityMatrix) -> None:
        """Identify orphaned and untested requirements."""
        sn_ids = {sn.id for sn in matrix.stakeholder_needs}

        # Orphaned SR: no parent SN
        for sr in matrix.system_requirements:
            if not sr.traces_to:
                matrix.orphaned_sr.append(sr.id)
            else:
                missing_parents = [t for t in sr.traces_to if t not in sn_ids]
                if missing_parents and not any(t in sn_ids for t in sr.traces_to):
                    matrix.orphaned_sr.append(sr.id)

        # Orphaned SUB: no parent SR
        sr_ids = {sr.id for sr in matrix.system_requirements}
        for sub in matrix.subsystem_requirements:
            if not sub.traces_to:
                matrix.orphaned_sub.append(sub.id)
            else:
                if not any(t in sr_ids for t in sub.traces_to):
                    matrix.orphaned_sub.append(sub.id)

        # Untested SR: no associated test case
        for sr in matrix.system_requirements:
            if sr.id not in matrix.sr_to_tc:
                matrix.untested_sr.append(sr.id)

        # Untested SUB: no associated test case
        for sub in matrix.subsystem_requirements:
            if sub.id not in matrix.sub_to_tc:
                matrix.untested_sub.append(sub.id)


# ── CLI Entry Point ───────────────────────────────────────────────────────────


def main() -> None:
    repo_root = Path(__file__).parent.parent
    requirements_dir = repo_root / "requirements"
    test_cases_path = repo_root / "verification" / "test_cases.yaml"
    output_path = repo_root / "results" / "traceability_summary.json"

    print("Autonomous Campus Shuttle -- Traceability Builder")
    print("=" * 60)

    # Parse requirements
    parser = RequirementParser(requirements_dir)
    db = parser.parse_all()

    if parser.parse_errors:
        print("Parse errors detected:")
        for err in parser.parse_errors:
            print(f"  ERROR: {err}")
        return

    # Build traceability matrix
    builder = TraceabilityBuilder(db, test_cases_path)
    matrix = builder.build()

    # Print human-readable table
    builder.print_matrix_table(matrix)

    # Generate JSON summary
    summary = builder.to_json_summary(matrix)

    # Coverage report
    print(f"\n{'=' * 60}")
    print("COVERAGE METRICS")
    print(f"{'=' * 60}")
    s = summary["summary"]
    print(f"  SR Test Coverage  : {s['sr_test_coverage_pct']:.1f}%")
    print(f"  SUB Test Coverage : {s['sub_test_coverage_pct']:.1f}%")
    print(f"  Total Test Cases  : {s['total_test_cases']}")

    # Save JSON
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"\nTraceability summary saved to: {output_path}")

    if builder.warnings:
        print(f"\nWarnings ({len(builder.warnings)}):")
        for w in builder.warnings:
            print(f"  WARN: {w}")


if __name__ == "__main__":
    main()
